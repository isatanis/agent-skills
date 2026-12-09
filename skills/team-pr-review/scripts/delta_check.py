#!/usr/bin/env python3
"""Does a PR's head carry any code I have not already reviewed or approved?

Compares the PR's commits now against the SHA of my latest review on it (plus
the approved heads of any --approved-prs, e.g. stacked PRs merged into it):

  no_new_code  - every non-merge commit is patch-identical to one I reviewed,
                 to an approved PR's commit, or to a commit already on the
                 repo's default branch; every merge commit's tree is reproduced
                 by `git merge-tree` (no hand-made conflict resolution)
  new_code     - lists the commits and merges that need a worker
  unknown      - the reviewed SHA could not be fetched; treat as new_code

Usage: delta_check.py --repo owner/name --pr N [--approved-prs 1,2] [--reviewed SHA] [--json]
Requires an authenticated `gh`, git >= 2.38, and ~/.config/team-pr-review/config.json.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

CONFIG = Path.home() / ".config" / "team-pr-review" / "config.json"
DEFAULT_BRANCH_DEPTH = 400


def run(*cmd: str, cwd: str | None = None, ok: tuple[int, ...] = (0,), stdin: str | None = None) -> subprocess.CompletedProcess:
    done = subprocess.run(cmd, cwd=cwd, text=True, errors="replace", capture_output=True, input=stdin)
    if done.returncode not in ok:
        sys.exit(f"{' '.join(cmd[:4])} failed: {done.stderr.strip()}")
    return done


def gh_json(*args: str):
    return json.loads(run("gh", *args).stdout or "null")


def repo_entry(config: dict, slug: str) -> dict:
    repos = config.get("repos") or []
    if repos and isinstance(repos[0], dict):
        for entry in repos:
            if entry.get("slug") == slug:
                return entry
        sys.exit(f"{slug} is not in config.repos; run scripts/onboard.py")
    name = slug.split("/")[-1]
    clones = config.get("clones") or {}
    if name not in clones:
        sys.exit(f"no clone for {slug}; run scripts/onboard.py")
    return {"slug": slug, "clone": clones[name], "default_base": "main"}


def my_review_shas(repo: str, number: int, me: str, approved_only: bool) -> list[str]:
    pages = gh_json("api", "--paginate", "--slurp", f"repos/{repo}/pulls/{number}/reviews") or []
    reviews = [
        r
        for page in pages
        for r in (page if isinstance(page, list) else [])
        if (r.get("user") or {}).get("login") == me
        and r.get("commit_id")
        and r.get("submitted_at")
        and r.get("state") != "PENDING"
    ]
    if approved_only:
        reviews = [r for r in reviews if r["state"] == "APPROVED"]
    reviews.sort(key=lambda r: r["submitted_at"])
    return [r["commit_id"] for r in reviews]


def fetchable(clone: str, sha: str) -> bool:
    if run("git", "cat-file", "-e", f"{sha}^{{commit}}", cwd=clone, ok=(0, 1, 128)).returncode == 0:
        return True
    return run("git", "fetch", "-q", "origin", sha, cwd=clone, ok=(0, 1, 128)).returncode == 0


def commits(clone: str, rev_range: list[str], merges: bool) -> list[str]:
    flag = "--merges" if merges else "--no-merges"
    out = run("git", "rev-list", flag, *rev_range, cwd=clone).stdout
    return out.split()


def patch_ids(clone: str, shas: list[str]) -> dict[str, str]:
    if not shas:
        return {}
    shown = run("git", "show", "--no-color", "--pretty=format:commit %H", *shas, cwd=clone).stdout
    out = run("git", "patch-id", "--stable", cwd=clone, stdin=shown).stdout
    return {sha: pid for pid, sha in (line.split() for line in out.splitlines())}


def subject_and_files(clone: str, sha: str) -> dict:
    subject = run("git", "log", "-1", "--format=%s", sha, cwd=clone).stdout.strip()
    files = run("git", "diff-tree", "--no-commit-id", "--name-only", "-r", sha, cwd=clone).stdout.split()
    return {"sha": sha[:8], "subject": subject, "files": files}


def merge_reproduces(clone: str, merge: str) -> str:
    parents = run("git", "rev-list", "--parents", "-n1", merge, cwd=clone).stdout.split()[1:]
    if len(parents) != 2:
        return "octopus"
    done = run("git", "merge-tree", "--write-tree", *parents, cwd=clone, ok=(0, 1))
    if done.returncode == 1:
        return "conflicted"
    tree = done.stdout.split()[0]
    actual = run("git", "rev-parse", f"{merge}^{{tree}}", cwd=clone).stdout.strip()
    return "clean" if tree == actual else "hand_edited"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--pr", type=int, required=True)
    parser.add_argument("--approved-prs", default="")
    parser.add_argument("--reviewed")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not CONFIG.exists():
        sys.exit(f"no config at {CONFIG}; run scripts/onboard.py")
    config = json.loads(CONFIG.read_text())
    entry = repo_entry(config, args.repo)
    clone = entry["clone"]
    me = config["github_login"]
    default = entry.get("default_base") or "main"

    pr = gh_json("pr", "view", str(args.pr), "-R", args.repo, "--json", "baseRefName,headRefOid")
    base, head = pr["baseRefName"], pr["headRefOid"]
    run("git", "fetch", "-q", "origin", base, default, f"pull/{args.pr}/head", cwd=clone)

    reviewed = [args.reviewed] if args.reviewed else my_review_shas(args.repo, args.pr, me, approved_only=False)
    result = {"repo": args.repo, "pr": args.pr, "head": head[:8],
              "reviewed": reviewed[-1][:8] if reviewed else None}
    if not reviewed:
        print(json.dumps({**result, "verdict": "new_code", "reason": "never reviewed"}))
        return

    known_heads = [reviewed[-1]]
    for number in filter(None, args.approved_prs.split(",")):
        known_heads += my_review_shas(args.repo, int(number), me, approved_only=True)[-1:]
    missing = [sha[:8] for sha in known_heads if not fetchable(clone, sha)]
    if missing:
        print(json.dumps({**result, "verdict": "unknown", "reason": f"cannot fetch {missing}"}))
        return

    known = set()
    for sha in known_heads:
        known |= set(patch_ids(clone, commits(clone, [f"origin/{default}..{sha}"], merges=False)).values())
    on_default = set(patch_ids(clone, commits(clone, ["-n", str(DEFAULT_BRANCH_DEPTH), f"origin/{default}"], merges=False)).values())

    now = commits(clone, [f"origin/{base}..{head}"], merges=False)
    now_ids = patch_ids(clone, now)
    now_pid_set = set(now_ids.values())
    new, cherry_picks = [], []
    for sha in now:
        pid = now_ids.get(sha)
        if pid is None or pid in known:
            continue
        if pid in on_default:
            cherry_picks.append(sha[:8])
        else:
            new.append(subject_and_files(clone, sha))

    prev_commits = commits(clone, [f"origin/{base}..{reviewed[-1]}"], merges=False)
    prev_ids = patch_ids(clone, prev_commits)
    dropped = []
    for sha in prev_commits:
        pid = prev_ids.get(sha)
        if pid is not None and pid not in now_pid_set and pid not in on_default:
            dropped.append(subject_and_files(clone, sha))

    merges = commits(clone, [f"origin/{base}..{head}", "--not", *known_heads], merges=True)
    bad_merges = []
    for sha in merges:
        state = merge_reproduces(clone, sha)
        if state != "clean":
            bad_merges.append({"sha": sha[:8], "state": state})

    verdict = "new_code" if new or dropped or bad_merges else "no_new_code"
    result.update(verdict=verdict, new_commits=new, dropped_commits=dropped, unreproduced_merges=bad_merges,
                  default_branch_cherry_picks=cherry_picks, clean_merges=len(merges) - len(bad_merges))
    if args.json:
        print(json.dumps(result, indent=1))
    else:
        print(f"{args.repo.split('/')[1]}#{args.pr} {result['reviewed']}..{result['head']}: {verdict}")
        for commit in new:
            print(f"  new     {commit['sha']} {commit['subject']} ({len(commit['files'])} files)")
        for commit in dropped:
            print(f"  dropped {commit['sha']} {commit['subject']} ({len(commit['files'])} files)")
        for merge in bad_merges:
            print(f"  merge   {merge['sha']} {merge['state']}")


if __name__ == "__main__":
    main()
