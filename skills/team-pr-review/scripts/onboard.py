#!/usr/bin/env python3
"""Detect this machine's settings for team-pr-review and write the config.

Usage:
  onboard.py              detect, merge with any existing config, write it, print it
  onboard.py --check      print the config and exit 1 if anything still needs the user
  onboard.py --set k=v    set values the user supplied

Config: ~/.config/team-pr-review/config.json. Nothing in this file names a team or a repo.
"""

import argparse
import json
import shutil
import socket
import subprocess
import sys
from pathlib import Path

CONFIG = Path.home() / ".config" / "team-pr-review" / "config.json"
LOCAL_MD = Path.home() / ".config" / "agent-skills" / "local.md"
SEARCH_ROOTS = ["Documents/GitHub", "GitHub", "code", "src", "dev", "projects", "workspace", "repos", ""]
FIRST_PORT = 5441


def run(*cmd: str) -> str:
    try:
        done = subprocess.run(cmd, text=True, capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def github_login() -> str | None:
    return run("gh", "api", "user", "--jq", ".login") or None


def remote_slug(url: str) -> str | None:
    url = url.strip().removesuffix(".git")
    if not url:
        return None
    if "://" in url:
        path = url.split("://", 1)[1].split("/", 1)[-1]
    elif ":" in url:
        path = url.split(":", 1)[1]
    else:
        return None
    parts = [p for p in path.strip("/").split("/") if p]
    return f"{parts[-2]}/{parts[-1]}".lower() if len(parts) >= 2 else None


def find_clone(slug: str) -> str | None:
    name = slug.split("/")[-1]
    target = slug.lower()
    home = Path.home()
    for root in SEARCH_ROOTS:
        base = home / root
        if not base.is_dir():
            continue
        for candidate in [base / name, *base.glob("*")]:
            if not (candidate / ".git").exists():
                continue
            if remote_slug(run("git", "-C", str(candidate), "remote", "get-url", "origin")) == target:
                return str(candidate)
    return None


def default_branch(clone: str) -> str:
    ref = run("git", "-C", clone, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if ref.startswith("origin/"):
        return ref.split("/", 1)[1]
    return "main"


def port_free(port: int) -> bool:
    with socket.socket() as sock:
        return sock.connect_ex(("127.0.0.1", port)) != 0


def free_port(start: int) -> int:
    return next((port for port in range(start, start + 50) if port_free(port)), start)


def blank_repo(slug: str, clone: str | None) -> dict:
    package = ""
    if clone and (Path(clone) / "backend" / "tests").is_dir():
        package = "backend"
    return {
        "slug": slug,
        "clone": clone,
        "default_base": default_branch(clone) if clone else None,
        "package_dir": package,
        "test_cmd": None,
        "needs_db": False,
        "ci_jobs": [],
        "notes": "",
    }


def models_from_local_md() -> dict:
    found = {"high_risk": None, "routine": None}
    if not LOCAL_MD.exists():
        return found
    for line in LOCAL_MD.read_text().splitlines():
        if ":" not in line:
            continue
        label, raw_value = line.split(":", 1)
        lower = label.lower()
        value = raw_value.strip().strip("`") or None
        if not value:
            continue
        if found["high_risk"] is None and ("high-risk" in lower or "high risk" in lower):
            found["high_risk"] = value
        elif found["routine"] is None and ("routine" in lower or "lightweight" in lower):
            found["routine"] = value
    return found


def upgrade(previous: dict) -> dict:
    """Turn a legacy clones/repos-as-strings config into repo entries."""
    repos = previous.get("repos") or []
    if repos and isinstance(repos[0], dict):
        return previous
    clones = previous.get("clones") or {}
    entries = []
    for slug in repos:
        name = slug.split("/")[-1]
        clone = clones.get(name)
        entry = blank_repo(slug, clone if clone and Path(clone, ".git").exists() else None)
        if clone:
            entry["clone"] = clone
        entries.append(entry)
    upgraded = dict(previous)
    upgraded["repos"] = entries
    return upgraded


def detect(previous: dict) -> dict:
    cfg = upgrade(previous)
    cfg["github_login"] = github_login() or cfg.get("github_login")
    entries = []
    for entry in cfg.get("repos") or []:
        clone = entry.get("clone")
        if not clone or not Path(clone, ".git").exists():
            clone = find_clone(entry["slug"])
        merged = blank_repo(entry["slug"], clone)
        for key, value in entry.items():
            if value not in (None, "", []):
                merged[key] = value
        if clone and not merged.get("default_base"):
            merged["default_base"] = default_branch(clone)
        merged["clone"] = clone
        entries.append(merged)
    cfg["repos"] = entries
    cfg["scratch_root"] = cfg.get("scratch_root") or str(Path.home() / ".cache" / "team-pr-review")
    db = dict(cfg.get("db") or {})
    db.setdefault("container", "pr-review-pg")
    db.setdefault("image", "postgres:17")
    mapped = run("docker", "port", db["container"], "5432/tcp").split(":")[-1]
    port = int(mapped) if mapped.isdigit() else db.get("port")
    if not port or (not mapped.isdigit() and not port_free(port)):
        port = free_port(FIRST_PORT)
    db["port"] = port
    cfg["db"] = db
    cfg["tools"] = {tool: bool(shutil.which(tool)) for tool in ("gh", "git", "docker")}
    cfg["docker_running"] = bool(run("docker", "info", "--format", "{{.ServerVersion}}"))
    cfg.setdefault("ignore_authors", ["dependabot", "dependabot[bot]", "github-actions[bot]"])
    cfg.setdefault("settle_minutes", 15)
    cfg.setdefault("schedule", "7,37 9-17 * * 1-5")
    cfg.setdefault("artifact_language", "English")
    models = dict(cfg.get("models") or {})
    for key, value in models_from_local_md().items():
        if value and not models.get(key):
            models[key] = value
    cfg["models"] = models
    cfg.setdefault("onboarded", False)
    return cfg


def missing(cfg: dict) -> list[str]:
    gaps = []
    if not cfg.get("github_login"):
        gaps.append("github_login: run `gh auth login`")
    if not cfg.get("tools", {}).get("gh"):
        gaps.append("tools.gh: not installed")
    if not cfg.get("tools", {}).get("git"):
        gaps.append("tools.git: not installed")
    repos = cfg.get("repos") or []
    if not repos:
        gaps.append("repos: comma-separated owner/name list (onboard.py --set repos=owner/a,owner/b)")
    needs_db = False
    for entry in repos:
        slug = entry.get("slug")
        if not entry.get("clone"):
            gaps.append(f"repo:{slug}.clone: local clone not found")
        if not entry.get("default_base"):
            gaps.append(f"repo:{slug}.default_base: set the integration branch")
        if not entry.get("test_cmd"):
            gaps.append(f"repo:{slug}.test_cmd: command from the repo's AGENTS.md")
        needs_db = needs_db or bool(entry.get("needs_db"))
    if needs_db and not cfg.get("docker_running"):
        gaps.append("docker_running: Docker is not running (a watched repo needs the scratch database)")
    models = cfg.get("models") or {}
    if not models.get("high_risk") or not models.get("routine"):
        gaps.append("models: set models.high_risk and models.routine (or run agent-onboard first)")
    return gaps


def parse_value(raw: str):
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def set_values(cfg: dict, pairs: list[str]) -> dict:
    for pair in pairs:
        key, _, raw = pair.partition("=")
        value = parse_value(raw)
        if key == "repos" and isinstance(value, str):
            wanted = [slug.strip() for slug in value.split(",") if slug.strip()]
            by_slug = {entry["slug"]: entry for entry in cfg.get("repos") or []}
            cfg["repos"] = [by_slug.get(slug) or blank_repo(slug, None) for slug in wanted]
            continue
        if key.startswith("repo:"):
            slug, _, field = key[len("repo:"):].rpartition(".")
            entries = cfg.setdefault("repos", [])
            entry = next((item for item in entries if item.get("slug") == slug), None)
            if entry is None:
                entry = blank_repo(slug, None)
                entries.append(entry)
            entry[field] = value
            continue
        node = cfg
        *parents, leaf = key.split(".")
        for part in parents:
            node = node.setdefault(part, {})
        node[leaf] = value
    return cfg


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--set", nargs="+", default=[])
    args = parser.parse_args()
    previous = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
    if args.check and not args.set:
        cfg = upgrade(previous) if previous else {}
    else:
        cfg = detect(set_values(upgrade(previous), args.set))
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        Path(cfg["scratch_root"]).mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps(cfg, indent=1) + "\n")
    gaps = missing(cfg) if cfg else ["config: not created yet"]
    print(json.dumps({"config_path": str(CONFIG), "config": cfg, "needs_user": gaps}, indent=1))
    if args.check and gaps:
        sys.exit(1)


if __name__ == "__main__":
    main()
