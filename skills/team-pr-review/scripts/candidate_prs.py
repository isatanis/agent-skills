#!/usr/bin/env python3
"""List open teammate PRs across the watched repos, bucketed by review state.

Buckets (relative to my latest review on the PR):
  new        - I never reviewed it
  updated    - non-merge commits or author replies landed after my latest review
  waiting    - I reviewed (comment / changes requested) and nothing changed since
  approved   - my latest review is APPROVED and no non-merge commit landed since

Usage: candidate_prs.py [--repos owner/a,owner/b] [--max-age-days 0] [--json]
Repos default to ~/.config/team-pr-review/config.json. Requires an authenticated `gh`.
"""

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

CONFIG = Path.home() / ".config" / "team-pr-review" / "config.json"
BUILTIN_BOTS = {"dependabot", "dependabot[bot]", "github-actions[bot]"}
FIELDS = "number,title,author,isDraft,headRefName,baseRefName,reviewRequests,latestReviews,commits,url,headRefOid,updatedAt"


def gh(*args: str) -> str:
    done = subprocess.run(["gh", *args], text=True, capture_output=True)
    if done.returncode != 0:
        sys.exit(f"gh {' '.join(args[:4])} failed: {done.stderr.strip()}")
    return done.stdout


def load_config() -> dict:
    if not CONFIG.exists():
        sys.exit(f"no config at {CONFIG}; run scripts/onboard.py")
    return json.loads(CONFIG.read_text())


def configured_repos(config: dict) -> list[str]:
    repos = config.get("repos") or []
    if not repos:
        sys.exit("config.repos is empty; run scripts/onboard.py")
    if isinstance(repos[0], str):
        return repos
    return [repo["slug"] for repo in repos]


def my_login() -> str:
    return gh("api", "user", "--jq", ".login").strip()


def replies_after(repo: str, number: int, author: str, since: str) -> int:
    count = 0
    for path in (f"repos/{repo}/pulls/{number}/comments", f"repos/{repo}/issues/{number}/comments"):
        out = gh("api", "--paginate", path, "--jq",
                 f'.[] | select(.user.login=="{author}" and .created_at > "{since}") | .id')
        count += len(out.split())
    return count


def minutes_since_push(pr: dict) -> int | None:
    dates = [c["committedDate"] for c in pr.get("commits", []) if c.get("committedDate")]
    if not dates:
        return None
    newest = dt.datetime.fromisoformat(max(dates).replace("Z", "+00:00"))
    return int((dt.datetime.now(dt.timezone.utc) - newest).total_seconds() // 60)


def bucket(pr: dict, me: str, repo: str) -> dict:
    mine = [r for r in pr.get("latestReviews", []) if (r.get("author") or {}).get("login") == me]
    last = max(mine, key=lambda r: r["submittedAt"]) if mine else None
    requested = any(
        (r.get("login") == me) or (r.get("__typename") == "Team")
        for r in pr.get("reviewRequests", [])
    )
    author = (pr.get("author") or {}).get("login") or "ghost"
    info = {
        "repo": repo,
        "number": pr["number"],
        "title": pr["title"],
        "author": author,
        "base": pr["baseRefName"],
        "head": pr["headRefName"],
        "head_sha": pr["headRefOid"],
        "url": pr["url"],
        "review_requested": requested,
        "minutes_since_push": minutes_since_push(pr),
    }
    if last is None:
        return {**info, "bucket": "new"}
    since = last["submittedAt"]
    new_commits = [
        c for c in pr.get("commits", [])
        if c["committedDate"] > since and not c["messageHeadline"].startswith("Merge ")
    ]
    replies = replies_after(repo, pr["number"], author, since)
    info.update(my_last_review=last["state"], my_last_review_at=since,
                new_commits=len(new_commits), author_replies=replies)
    if last["state"] == "APPROVED" and not new_commits:
        return {**info, "bucket": "approved"}
    if new_commits or replies:
        return {**info, "bucket": "updated"}
    return {**info, "bucket": "waiting"}


def main() -> None:
    config = load_config()
    parser = argparse.ArgumentParser()
    parser.add_argument("--repos", default=",".join(configured_repos(config)))
    parser.add_argument("--max-age-days", type=int, default=0,
                        help="skip PRs not updated within this many days (0 = no limit)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    me = my_login()
    ignored = BUILTIN_BOTS | set(config.get("ignore_authors") or [])
    cutoff = None
    if args.max_age_days:
        cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=args.max_age_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = []
    for repo in filter(None, args.repos.split(",")):
        prs = json.loads(gh("pr", "list", "-R", repo, "--state", "open", "--limit", "40", "--json", FIELDS))
        for pr in prs:
            author = (pr.get("author") or {}).get("login") or "ghost"
            if pr["isDraft"] or author == me or author in ignored:
                continue
            if cutoff and pr["updatedAt"] < cutoff:
                continue
            rows.append(bucket(pr, me, repo))
    order = {"updated": 0, "new": 1, "waiting": 2, "approved": 3}
    rows.sort(key=lambda r: (order[r["bucket"]], r["repo"], r["number"]))
    if args.json:
        json.dump(rows, sys.stdout, indent=1)
        return
    for row in rows:
        extra = ""
        if row["bucket"] in ("updated", "waiting"):
            extra = f" (last={row['my_last_review']}, +{row['new_commits']} commits, {row['author_replies']} replies)"
        req = " [review requested]" if row["review_requested"] else ""
        print(f"{row['bucket']:8} {row['repo'].split('/')[1]}#{row['number']} {row['author']}: {row['title']}{req}{extra}")
        print(f"         {row['base']} <- {row['head']}")


if __name__ == "__main__":
    main()
