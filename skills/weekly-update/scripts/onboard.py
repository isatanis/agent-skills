#!/usr/bin/env python3
"""Detect this machine's settings for weekly-update and write the config.

Usage:
  onboard.py              detect, merge with any existing config, write it, print it
  onboard.py --check      print the config and exit 1 if anything still needs the user
  onboard.py --set k=v    set values the user supplied

Config: ~/.config/weekly-update/config.json. Nothing in this file names a team, org, or database.
"""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

CONFIG = Path.home() / ".config" / "weekly-update" / "config.json"


def run(*cmd: str) -> str:
    try:
        done = subprocess.run(cmd, text=True, errors="replace", capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def github_login() -> str | None:
    return run("gh", "api", "user", "--jq", ".login") or None


def github_orgs() -> list[str]:
    out = run("gh", "api", "--paginate", "user/orgs", "--jq", ".[].login")
    return [line.strip() for line in out.splitlines() if line.strip()]


def default_author_name() -> str | None:
    return run("git", "config", "--global", "user.name") or run("gh", "api", "user", "--jq", ".name") or None


def detect(previous: dict) -> dict:
    cfg = dict(previous)
    cfg["github_login"] = github_login() or cfg.get("github_login")
    cfg["author_name"] = cfg.get("author_name") or default_author_name()
    cfg.setdefault("github_orgs", [])
    cfg.setdefault("extra_repos", [])
    cfg.setdefault("integration_branch", "")

    weekly = dict(cfg.get("weekly_db") or {})
    weekly.setdefault("name", "")
    weekly.setdefault("data_source_url", "")
    weekly.setdefault("database_url", "")
    weekly.setdefault("week_starting_prop", "Week starting")
    weekly.setdefault("week_ending_prop", "Week ending")
    weekly.setdefault("page_title_format", "DD.MM.YYYY – DD.MM.YYYY")
    weekly.setdefault("page_icon", "📅")
    weekly.setdefault(
        "opening_line_template",
        "**Weekly update:** D–D Month YYYY. Updates are grouped by person: add your own section with your name as the heading.",
    )
    cfg["weekly_db"] = weekly

    rfc = dict(cfg.get("rfc_db") or {})
    rfc.setdefault("enabled", False)
    rfc.setdefault("name", "")
    rfc.setdefault("data_source_url", "")
    rfc.setdefault("database_url", "")
    rfc.setdefault("author_prop", "Author")
    rfc.setdefault("number_prop", "RFC #")
    rfc.setdefault("date_props", ["Created", "Proposed on"])
    rfc.setdefault(
        "filter_properties",
        ["Name", "RFC #", "Status", "Rollout", "PRs", "Proposed on", "Created", "Reviewers"],
    )
    cfg["rfc_db"] = rfc

    tracker = dict(cfg.get("issue_tracker") or {})
    tracker.setdefault("key_pattern", "")
    tracker.setdefault("url_template", "")
    cfg["issue_tracker"] = tracker

    cfg.setdefault("artifact_language", "English")
    cfg["tools"] = {"gh": bool(shutil.which("gh"))}
    cfg.setdefault("onboarded", False)
    return cfg


def missing(cfg: dict) -> list[str]:
    gaps = []
    if not (cfg.get("tools") or {}).get("gh"):
        gaps.append("tools.gh: install and authenticate GitHub CLI (`gh auth login`)")
    if not cfg.get("github_login"):
        gaps.append("github_login: run `gh auth login`")
    if not cfg.get("author_name"):
        gaps.append("author_name: your display name for the `## <Name>` section heading")
    if not (cfg.get("github_orgs") or []):
        gaps.append("github_orgs: comma-separated GitHub orgs to include (onboard.py --set github_orgs=org-a,org-b)")
    weekly = cfg.get("weekly_db") or {}
    if not weekly.get("data_source_url"):
        gaps.append("weekly_db.data_source_url: Notion collection:// URL of your Weekly Updates database")
    rfc = cfg.get("rfc_db") or {}
    if rfc.get("enabled") and not rfc.get("data_source_url"):
        gaps.append("rfc_db.data_source_url: Notion collection:// URL of your RFC index database (or set rfc_db.enabled=false)")
    if not cfg.get("onboarded"):
        gaps.append("onboarded: confirm settings and set onboarded=true")
    return gaps


def parse_value(raw: str):
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


LIST_KEYS = {"github_orgs", "extra_repos", "rfc_db.date_props", "rfc_db.filter_properties"}


def set_values(cfg: dict, pairs: list[str]) -> dict:
    for pair in pairs:
        if "=" not in pair:
            sys.exit(f"invalid --set argument (expected key=value): {pair}")
        key, _, raw = pair.partition("=")
        value = parse_value(raw)
        if key in LIST_KEYS:
            if isinstance(value, list):
                value = [str(item).strip() for item in value if str(item).strip()]
            elif value is None:
                value = []
            else:
                value = [item.strip() for item in str(value).split(",") if item.strip()]
        node = cfg
        *parents, leaf = key.split(".")
        for part in parents:
            if not isinstance(node.get(part), dict):
                node[part] = {}
            node = node[part]
        node[leaf] = value
    return cfg


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--set", action="extend", nargs="+", default=[])
    args = parser.parse_args()
    previous = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
    if args.check and not args.set:
        cfg = previous if previous else {}
    else:
        cfg = detect(set_values(dict(previous), args.set))
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps(cfg, indent=2) + "\n")
    gaps = missing(cfg) if cfg else ["config: not created yet"]
    payload = {
        "config_path": str(CONFIG),
        "config": cfg,
        "needs_user": gaps,
    }
    if not args.check:
        payload["detected_orgs"] = github_orgs()
    print(json.dumps(payload, indent=2))
    if args.check and gaps:
        sys.exit(1)


if __name__ == "__main__":
    main()
