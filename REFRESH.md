# Daily refresh instructions

The "Daily refresh" GitHub Action (.github/workflows/daily-refresh.yml) follows this file once a day. GitHub stats and stars refresh separately (the "Refresh GitHub stats" Action), so leave those numbers alone.

The goal is a single pull request a human can review in a few minutes. **Nothing goes live until that pull request is merged.** Never push to `main`.

## 0. Do the searching every time

The `checked` dates only record when GitHub stats were last pulled. They don't mean anyone looked for news or new people. Do the searches below on every run, even if the data looks fresh:

- At least one web search per listed person for recent coverage.
- At least 10 searches for new people and skills across different fields.

Only after those searches may you conclude there's nothing new.

## Report

At the end of every run, write a short report to `/tmp/refresh-report.md`: how many searches you ran, what you found, what you proposed or why you proposed nothing, and the PR link if you opened one. The workflow shows it on the run page.

## 1. New coverage ("Seen in")

For each person in `data/people.json`, look for coverage from the past 7 days about them **and their Claude skills or setup**: articles, podcasts, videos, talks, Hacker News threads with 100+ points, newsletters.

- Open each link and confirm it is real and clearly about them. Use the real headline.
- Add at most one new item per person per day, and keep each person's `press` at 3 items: newest first, dropping the oldest.
- Follow the `press` rules in `data/README.md`.

## 2. New people and skills (proposals)

Look for people who newly publish Claude skills or Claude Code setups and meet the listing bar in `data/README.md`: a leading role at a well-known company or project, 10k+ GitHub followers, or a setup repo with 10k+ stars. Prefer fields that are thin today, such as writing, marketing, product, science and security.

- Propose at most 3 people and 3 skills per day. Zero is a fine answer: don't stretch to fill the quota.
- For each new person, fill every required field in `data/README.md`, including sourced `credentials`, `stats` from `gh api graphql`, `evidence` and a `safety` check (below). Save their GitHub avatar to `avatars/<handle>.jpg` with the curl command in `data/README.md`.
- Never add anyone who asked to be removed. Check closed issues labelled `removal` or titled "Remove".

- Never propose the same thing twice. Before searching, list what is already in `data/`, in the open refresh pull request, and in refresh pull requests that were closed without merging (`gh pr list --state closed --search "Daily refresh" --json number,title,body,mergedAt`). A closed one means the owner said no.
- Open every link you add and check that it still shows what you expect. Expired domains get taken over by spam, including links in a repo's README.

## 3. Safety check for new entries

Read the repo's files with `gh api` (never install it or run its code). Note any hooks, MCP servers, bundled scripts, network calls, reading of keys or cookies, unpinned installs, and open security issues. Set `safety.level` to `clear`, `review` or `caution` as `data/README.md` describes. If you find an open, serious security problem (malware, credential theft, hidden instructions to the agent), don't propose the entry. Explain why in the pull request instead.

## 4. Open the pull request

- Only one refresh pull request is open at a time. If the workflow says one is open, its branch is already checked out: add today's finds there, push, and update the title and body with `gh pr edit` so they cover everything in it.
- Otherwise use a new branch: `refresh/YYYY-MM-DD`.
- Run `python3 build.py`. It must succeed, and `data/*.json` must still parse.
- Title: `Daily refresh YYYY-MM-DD: N new people, N skills, N news`.
- Body: one section per new person or skill, giving who they are, why they meet the bar (with links), the evidence level, the safety level and anything doubtful. Then list the news items with links.
- If nothing new was found, don't open a pull request, and leave any open one as it is.

## Rules

- Paraphrase. Never copy more than a few words from any source.
- Every claim links to a source you opened.
- Don't edit `index.html`, `build.py`, workflows or this file.
