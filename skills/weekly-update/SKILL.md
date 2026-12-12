---
name: weekly-update
description: >-
  Write your section of the team's weekly Notion update from a week of GitHub
  PRs, reviews, and optional RFCs, then add it after draft approval.
argument-hint: "Which week? (defaults to the last completed Mon–Fri) · add 'create' to create a missing week page"
disable-model-invocation: true
---

# Weekly update

Turn one week of your work into your `## <config.author_name>` section on the team's weekly Notion page, written in the style the other sections already use. Readers do not read code. The update is outcomes, not a PR list.

## 0. Config & onboarding

Machine- and team-specific settings live in `~/.config/weekly-update/config.json`: your display name, GitHub orgs, optional extra repos and integration branch, your Notion weekly-updates database, optional Notion RFC index database, and optional issue-tracker URL template. Below, `<config.x>` means a value from it.

On every run, check it first (`<skill-dir>` is the directory containing this `SKILL.md`):

```bash
python3 <skill-dir>/scripts/onboard.py --check
```

If that exits non-zero or `onboarded` is not `true`, onboard before anything else:

1. Run `python3 <skill-dir>/scripts/onboard.py` with no flags. It detects `gh`, your GitHub login, your default display name, and lists your GitHub orgs under `detected_orgs`.
2. Search Notion (`notion-search`) if the user names their Weekly Updates (or RFC index) database so you can resolve the exact `collection://` `data_source_url`, `database_url`, and property names directly via `notion-fetch`.
3. Ask about any remaining gaps in **one pass** (native structured question UI when available):
   - display name for the section heading (`author_name`);
   - which GitHub orgs count as work (`github_orgs`, excluding personal repos);
   - optional extra `org/repo` list for direct-commit sweeps (`extra_repos`) and integration branch (`integration_branch`, e.g. `dev` or empty if you merge directly to default);
   - Weekly Updates Notion database (`weekly_db.data_source_url`, `week_starting_prop`, `week_ending_prop`);
   - whether you track RFCs in a Notion database (`rfc_db.enabled` + `rfc_db.data_source_url` if yes);
   - optional issue-tracker key pattern and URL template (`issue_tracker.key_pattern`, e.g. `PROJ-\d+`, and `issue_tracker.url_template`, e.g. `https://example.atlassian.net/browse/{key}`).
4. Save everything with `onboard.py --set ... onboarded=true` and confirm `onboard.py --check` exits `0`.

Fixed defaults, overridden only by config or arguments:
- Author: `<config.github_login>` (from `gh api user --jq .login`).
- Window: the most recent completed Mon–Fri.
- Language: `<config.artifact_language>` (default English), whatever language the chat is in.

## 1. Fix the window and find the page

Resolve the arguments into `YYYY-MM-DD..YYYY-MM-DD` (Monday..Friday), then find the week's page by its `<config.weekly_db.week_starting_prop>` date via `notion-query-data-sources`:

```json
{"data":{"mode":"rows","data_source_url":"<config.weekly_db.data_source_url>",
 "filter":{"type":"group","operator":"and","filters":[{"type":"property","property":"<config.weekly_db.week_starting_prop>",
 "propertyType":"date","operator":"date_is","value":{"type":"exact","value":"<Monday>"}}]}}}
```

State the range, the `gh` login, and the page URL in one line.

- Page found: continue.
- Page missing: stop and ask. Create it only when the arguments say `create`: title formatted per `<config.weekly_db.page_title_format>` (default `DD.MM.YYYY – DD.MM.YYYY`), icon `<config.weekly_db.page_icon>` (default 📅), `<config.weekly_db.week_starting_prop>` and `<config.weekly_db.week_ending_prop>` set, opening line from `<config.weekly_db.opening_line_template>`.

Done when: the range, login, and an existing page URL are stated.

## 2. Read the page, then the neighbours

Fetch the week's page. If it already has a `## <config.author_name>` section, this run replaces only that section. Fetch the previous week's page as well, to copy the current heading and bullet conventions rather than trusting this file.

Done when: you know whether your section exists and have seen at least two other people's sections.

## 3. Gather merged PRs

`gh search commits` indexes default branches only, so search PRs instead (this catches merges into integration branches like `dev` too). Run it once per org in `<config.github_orgs>`:

```bash
gh search prs --owner ORG --author LOGIN --merged-at START..END --limit 100 \
  --json repository,number,title,url,createdAt \
  --template '{{range .}}{{.repository.nameWithOwner}} #{{.number}} {{.createdAt}} {{.title}}{{"\n"}}{{end}}'
```

Done when: every PR merged in the window across `<config.github_orgs>` is listed with repo, number, and title.

## 4. Gather PRs created in the window but not merged in it

PRs opened late in the week land the following week and never appear under `--merged-at`. Some are still open; others merged after the window ended (over the weekend or on the Monday you run this). Search by creation date with no state filter, then subtract the step 3 set:

```bash
gh search prs --owner ORG --author LOGIN --created START..END --limit 100 \
  --json repository,number,title,url,state,createdAt,closedAt \
  --template '{{range .}}{{.repository.nameWithOwner}} #{{.number}} {{.state}} {{.closedAt}} {{.title}}{{"\n"}}{{end}}'
```

Also list open PRs authored before the window that changed during it: the same command with `--updated START..END --state open` in place of `--created`.

Classify each PR left over:
- open: "Still open" inside the bullet of the work it belongs to;
- merged after the window: counts as that week's work, with its merge date in the bullet (e.g. "merged Monday 9 November");
- closed unmerged: leave out.

Done when: every PR created in the window is either in the merged set or classified above.

## 5. Sweep for work outside those PRs

Direct commits and commits merged by somebody else appear nowhere above. Check the default branch (and `<config.integration_branch>` if set) of every repo where you authored a PR in steps 3–4, plus any repo listed in `<config.extra_repos>`. Skip other repos; `gh repo list` across whole orgs is far too broad.

```bash
gh api -X GET "repos/ORG/REPO/commits" -f author=LOGIN -f sha=BRANCH \
  -f since=STARTT00:00:00Z -f until=ENDT23:59:59Z -f per_page=100 \
  --jq '.[] | [(.commit.author.date|.[0:10]), (.commit.message|split("\n")[0])] | @tsv'
```

A 404 means that repo/branch had no work. Each commit found either maps to a PR above or is carried forward on its own.

## 6. Read every PR body

```bash
gh api "repos/OWNER/REPO/pulls/NUMBER" \
  --jq '"\(.title) | +\(.additions)/-\(.deletions) in \(.changed_files) files | base=\(.base.ref) | merged=\(.merged_at)\n\(.body)"'
```

The body holds the reasoning, numbers, caveats, and follow-ups the title flattens away. Read open PRs' bodies too. If `<config.issue_tracker.key_pattern>` is set, pull matching issue keys from titles and bodies.

Done when: each PR has a one-sentence outcome plus any measured number, scope limit, or follow-up its body gives.

## 7. Gather reviews

```bash
gh search prs --owner ORG --reviewed-by LOGIN --updated START..END --limit 100 \
  --json repository,number,title,url,author \
  --template '{{range .}}{{.repository.nameWithOwner}} #{{.number}} {{.author.login}} {{.title}}{{"\n"}}{{end}}'
```

Drop your own PRs. Count a PR as reviewed this week only if one of your reviews has `submitted_at` inside the window (`--updated` also returns PRs reviewed earlier). Group the rest by author. Read your review verdicts and comments on them so the Reviews bullet states only what the reviews actually said:

```bash
gh api "repos/OWNER/REPO/pulls/NUMBER/reviews" \
  --jq '.[] | select(.user.login=="LOGIN") | [.state, (.submitted_at|.[0:10]), .body] | @tsv'
```

## 8. Gather RFCs you authored (optional)

If `<config.rfc_db.enabled>` is `false` (or `<config.rfc_db.data_source_url>` is empty), skip this step.

An RFC is work with no PR behind it, so steps 3–7 never see it. Query `<config.rfc_db.data_source_url>` in rows mode (`notion-query-data-sources`, filtering `<config.rfc_db.author_prop>` by `me`):

```json
{"data":{"mode":"rows","data_source_url":"<config.rfc_db.data_source_url>",
 "filter":{"type":"group","operator":"and","filters":[{"type":"property","property":"<config.rfc_db.author_prop>",
 "propertyType":"person","operator":"person_contains","value":{"type":"relative","value":"me"}}]},
 "sort":[{"property":"<config.rfc_db.number_prop>","direction":"descending"}],"limit":15,
 "filter_properties":<config.rfc_db.filter_properties>}}
```

Keep an RFC when any date property in `<config.rfc_db.date_props>` (default `Created`, `Proposed on`) falls inside the window. Ignore `Last edited`: it changes whenever anyone touches the page, so it says nothing about this week. An older RFC whose status changed this week (for example to Shipped) is not detectable from the index; include it only when a PR body or another page says so.

Fetch each kept RFC and read its callout (status, date, reviewers, related RFCs) and its `## 1. Summary`, then Motivation, Decisions, and Open Questions as needed. A long RFC can exceed the fetch limit and be saved to a file. Read it with `python3 -I`, cut from `## 1. Summary`, and strip HTML/XML tags with `re.sub(r"<[^>]+>","",text)`; do not read the whole file.

Done when: each RFC has its number, `Status`, date, one sentence on what it proposes, any measured number its text gives, and its open questions or reviewers. `Rollout: Not started` means nothing is built, so never describe the RFC as shipped or in progress of building. Use the RFC's own `Status` (Draft, In review, Accepted, Building, Shipped).

## 9. Write the section

Heading `## <config.author_name>`, then one bullet per piece of work. Use the form the page already uses:

```
- <b>Outcome headline</b> ([#NNN](https://github.com/ORG/REPO/pull/NNN), …) — what was wrong, what changed, and what is true now.
```

- The headline names what is now true for a user, an operator, or the team (e.g. search latency, an admin screen, a key that now works). It does not name a module, file, flag, or config key.
- Group PRs that make one outcome into one bullet; several PRs per bullet is normal. A bullet is three to five sentences; put deploy notes and limits in one closing sentence. Config names and flags belong in the body only when a reader must act on them, never in the headline.
- Carry numbers from the PR bodies (counts, percentages, latency), the weekday it landed, the branch or environment (matching the team's own terms from step 2), and any issue key formatted with `<config.issue_tracker.url_template>` when configured.
- Write "merged into `<branch>`" only from the PR's `base=` in step 6. A stacked PR that merged into another feature branch has not reached the integration branch; say which branch it landed on.
- Merged work is the update. A PR still open stays in its bullet as "Still open" with what it waits on. There is no separate In flight section and no headline count.
- RFCs from step 8 (if enabled): link each with `<mention url="RFC page URL">RFC-00NN: Title</mention>`, matching how other sections link RFCs. An RFC that is the design of PRs already in a bullet is mentioned inside that bullet (as "the build of RFC-00NN"). The rest go into one bullet placed just before Reviews, with a headline naming what the RFCs would change for a reader, not their titles. Per RFC give its status and date, what it proposes, one number from its text if it has one, and the open questions; reviewers only when the RFC names them. A bullet of several RFCs may run past five sentences, but keep each RFC to two or three.
- Close with one **Reviews** bullet of at most two sentences: how many PRs reviewed, whose, the topic in a few words, and the one finding that mattered if a review body states one. Name a PR number only for that finding.
- Match the other sections: no title, no Themes block, no Upcoming-tasks bullet, no `[CONFIRM]` or other placeholders. Every claim comes from GitHub, the PR bodies, the RFC pages, or the pages fetched in step 2; never from memory notes or guesses. Work with no GitHub or Notion trace (design talks, meetings, issue comments, manual staging checks) is not in the draft; step 10 says so.
- Use Notion-flavored markdown. Before writing, read `notion://docs/notion-flavored-markdown-spec` via `notion-fetch`.

Done when: every merged PR and every stray commit appears in exactly one bullet, every open PR is marked "Still open" inside its bullet, every RFC from step 8 is mentioned once, and Reviews is one bullet.

## 10. Show the draft, then write

Show the section and state what it leaves out (uncommitted local work, discussions, anything not on GitHub or in the RFC index). If RFCs were included, note that those facts come from Notion so the user can drop them. **Wait for the go-ahead before touching Notion.** The page is shared and people edit it while you work.

On approval:

1. Re-fetch the page immediately before writing.
2. No `## <config.author_name>` section: `insert_content` at the end of the page.
3. Section exists: `update_content`, replacing only that section's text.
4. Leave every other section byte-for-byte alone.
5. Report any warnings the write returns, and the page URL.

## Common mistakes

| Mistake | Fix |
|---|---|
| Counting personal repos | Search only `<config.github_orgs>` |
| Merged-only search | Run step 4 too |
| Rewriting the whole page | Touch only your section |
| Listing every reviewed PR | One short Reviews bullet |
| Leaving out RFCs because they have no PR | Run step 8 when `rfc_db.enabled` is true |
| Calling an RFC built or shipped | Use its `Status`; `Rollout: Not started` means no code |
| Choosing RFCs by `Last edited` | Use `<config.rfc_db.date_props>` inside the window |
| Writing before approval | Draft first, wait |
