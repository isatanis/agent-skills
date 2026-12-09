# Posting reviews

## Payload recipe

Build the JSON in python and pipe it to `gh api`. Inline shell quoting breaks on backticks and newlines, and zsh rejects bash-only substitutions such as `${!var}`.

```python
import json, subprocess
review = {
    "commit_id": "<full head sha>",          # gh pr view <n> --json headRefOid
    "event": "COMMENT",                        # or "APPROVE"
    "body": "<summary>",
    "comments": [                              # omit for an approval
        {"path": "src/x.py", "line": 61, "side": "RIGHT", "body": "<finding>"},
    ],
}
out = subprocess.run(
    ["gh", "api", "-X", "POST", "repos/<owner/repo>/pulls/<n>/reviews",
     "--input", "-", "--jq", '"\\(.state) \\(.html_url)"'],
    input=json.dumps(review), text=True, capture_output=True)
print(out.stdout, out.stderr)
```

The state must come back `COMMENTED` or `APPROVED`. `PENDING` means the review was created as a draft, usually because the body was empty or malformed. Delete it with `gh api -X DELETE repos/<owner/repo>/pulls/<n>/reviews/<id>` and post again.

Anchor lines must sit in the diff on the head SHA. Find them with `git show origin/<head>:<path> | grep -n "<code>"`. A line outside the diff makes the API reject the whole review. In that case, move the finding into the body.

## Inline comment shape

````
**<One-sentence claim, bolded.>** <Why it matters: 1–3 sentences tied to the
spec or to runtime behaviour.>

Repro (<where you ran it>):
```
<the minimal input>
# <observed result>, expected <x>
```
<Suggested fix in one or two sentences, offered, not dictated.>
````

Inline comments are for findings only (see `pr-worker.md` step 4). Non-blocking notes go in the review body, and dropped items are never posted.

## Review body

- One sentence on what you reviewed against: "Reviewed against the PR description."
- What you ran, and whether it passed.
- A "Checked and fine" list of at most three items, one line each.
- Findings with no single anchor line (for example a missing test for a finding-level risk).
- A "Non-blocking" list, one line each, only when there are any. Open it with "No change needed to merge:".

## Approval body

List what you re-checked and how: "Re-checked at the current head: <finding> now <observed>, …". Then the suite and CI status, then "LGTM." Name accepted deferrals and where the description records them.

## Tone

Thank no one and apologise for nothing. State the claim, the evidence and the fix. One review per PR per round. Never re-post a finding that is already open on the PR.
