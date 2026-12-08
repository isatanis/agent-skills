# Repos, tests, and the scratch environment

Read `~/.config/team-pr-review/config.json` first. If it is missing or a value you need is null, return `failed` with "run onboarding" rather than guessing a path. Each repo's `AGENTS.md` (or equivalent) is the source of truth for commands. The `notes` field on a repo entry is the machine-specific extra (how that repo's tests want a database, what not to import). Read both when a command fails.

## Config shape

```json
{
  "github_login": "<gh login>",
  "scratch_root": "<home>/.cache/team-pr-review",
  "settle_minutes": 15,
  "schedule": "7,37 9-17 * * 1-5",
  "artifact_language": "English",
  "ignore_authors": ["dependabot", "dependabot[bot]", "github-actions[bot]"],
  "models": {"high_risk": "<model>", "routine": "<model>"},
  "db": {"container": "pr-review-pg", "port": 5441, "image": "postgres:17"},
  "repos": [
    {
      "slug": "owner/name",
      "clone": "/absolute/path",
      "default_base": "main",
      "package_dir": "",
      "test_cmd": "<from AGENTS.md>",
      "needs_db": false,
      "ci_jobs": [{"name": "test", "when_paths": []}],
      "notes": ""
    }
  ],
  "onboarded": true
}
```

`onboard.py --set` keys:

- `repos=owner/a,owner/b` — watched repos (clones and default branches are detected)
- `repo:owner/name.clone=/path`
- `repo:owner/name.package_dir=backend`
- `repo:owner/name.test_cmd=...`
- `repo:owner/name.needs_db=true`
- `repo:owner/name.default_base=dev`
- `repo:owner/name.notes=...`
- `repo:owner/name.ci_jobs=[{"name":"test","when_paths":["src/"]}]`
- `onboarded=true`

## Scratch worktree

```bash
git -C <clone> fetch -q origin <head-branch> <base-branch>
git -C <clone> worktree add --detach <scratch>/wt-<repo>-<n> origin/<head-branch>
cd <scratch>/wt-<repo>-<n>/<package_dir>
```

Then install dependencies the way that repo's `AGENTS.md` says, and run `test_cmd`.

## Scratch database

Only for repos with `needs_db: true`. The skill owns one container, `<config.db.container>`, on `<config.db.port>`. Never bind any other port. Leave the container running between days. Only one worker uses it at a time.

```bash
docker ps -a --format '{{.Names}}' | grep -qx <container> || \
  docker run -d --name <container> -p <port>:5432 -e POSTGRES_PASSWORD=postgres <image>
docker start <container> >/dev/null
until docker exec <container> pg_isready -U postgres -h 127.0.0.1 >/dev/null 2>&1; do sleep 1; done
docker exec <container> psql -U postgres -qc "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
```

If the port is taken, or Docker is not running, return `failed` rather than picking another port. Apply the connection settings from that repo's `notes` (substitute `<port>`). Prefer the image that repo's CI uses when `notes` names one.

## Reading results

The full suite normally comes from CI (`gh pr checks <n>`). Local commands are for the targeted tests and for the cases in `pr-worker.md` where CI cannot vouch for the head.

Output-compression hooks can swallow a test runner's summary line. Write the output to a file under `<scratch_root>` and extract the failing lines from that file.

## Repro tests

Put throwaway repros in the worktree's test directory under a name that will not collide (`test_zz_review_repro`). Delete the file before removing the worktree.
