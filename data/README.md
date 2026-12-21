# Borrowed setups data

The page reads three files from this folder. Edit them and republish; no page code changes needed.

| File | What it holds |
|---|---|
| `people.json` | One record per person and their setup |
| `skills.json` | The "Popular skills" list |
| `directories.json` | The "Larger directories" list |

Each file is a JSON array with one record per line. Keep the commas between records and no comma after the last one.

## Add a person

Add a line to `people.json`:

```json
{"handle":"ghuser","name":"Full Name","role":"One line about who they are","setup":"Setup name","repo":"owner/repo","stars":"12k","license":"MIT","tags":["Workflow"],"about":"One or two sentences in your own words on what the setup does.","skills":["skill-one","/command-two"],"install":["/plugin marketplace add owner/repo","/plugin install name@marketplace"],"avatar":"avatars/ghuser.jpg","credentials":[{"text":"Staff engineer at Example Co, per their GitHub bio","url":"https://github.com/ghuser"}],"stats":{"followers":12000,"contributions":24000,"since":2014},"checked":"2026-12-21","field":"Design","links":[{"label":"example.com","url":"https://example.com"},{"label":"X","url":"https://x.com/ghuser"}],"press":[{"title":"Headline as published","outlet":"TechCrunch","type":"news","date":"2026-03","url":"https://…"}],"evidence":{"level":"none","summary":"No published test of whether it improves results.","items":[]},"takes":[{"side":"for","text":"Paraphrased point.","who":"HN commenter","url":"https://news.ycombinator.com/item?id=…"}]}
```

| Field | Required | Notes |
|---|---|---|
| `handle` | yes | Their GitHub username. Also their profile link: `#handle`. Must be unique. |
| `name` | yes | Their real name, as shown on GitHub. |
| `role` | yes | Well-known public facts only. |
| `setup` | yes | Short name of the setup, shown on the right of their row. |
| `repo` | yes | `owner/repo` of the setup's source. |
| `stars` | no | Approximate, like `12k`. Used for "Most starred" sorting. |
| `license` | no | As the repo states it. |
| `tags` | no | Become the filter chips automatically. Reuse existing ones where they fit: Workflow, Product, TDD, Quality, Harness, CLAUDE.md, Official, Tools, Dotfiles. |
| `about` | yes | Your own words, not copied README text. |
| `skills` | yes | Skill and command names exactly as the repo spells them. |
| `install` | no | Commands copied verbatim from the README, in the order to run them. Literal commands only: if the README tells an agent to follow a remote file, list the real command from that file and mention the guide in `about`. Leave `[]` if there's no one-line install. |
| `credentials` | yes | Two or three facts that make them credible, each with a `url` to its source (their GitHub profile, a repo, Wikipedia). Public, checkable facts only. |
| `stats` | yes | From GitHub: `followers`, `contributions` (past year, from their profile's contribution graph), `since` (year joined). |
| `checked` | yes | Date you pulled the stats, `YYYY-MM-DD`. |
| `field` | yes | The filter it appears under: Coding, Design, Writing, Marketing, Product, Research, Slides & media, Productivity, AI & data, Science or Security. A new value adds a new filter. |
| `links` | no | Their website and X, taken from their GitHub profile. Shown under their name. |
| `press` | no | "Seen in" coverage, up to 3: `title` (real headline), `outlet`, `type` (news, podcast, video, talk, hn, newsletter, post), `date` (`YYYY-MM`), `url`. Only links you opened and that are clearly about them; their own posts only when announcing the skill. Also feeds the "In the news" list. |
| `evidence` | yes | Does it help? `level`: `independent` (a third party compared with and without it), `author` (the author published their own measured results) or `none` (nothing solid; stars and installs don't count, nor tiny automated checks). `summary`: one sentence with the direction and numbers. `items`: up to 3 sources. |
| `takes` | no | Up to 2 `for` and 2 `against`: paraphrased in your own words (25 words max), about the setup itself, never the person, each linked to the exact comment, article or issue. `who` is generic, like "HN commenter". Note when a criticised problem has since been fixed. |
| `safety` | yes | Read-only check of the repo (never install or run it). `level`: `clear` (instructions or small scripts that do what they say, no open problems), `review` (hooks, MCP servers, network, keys or cookies, downloads at install: fine, but read first) or `caution` (an open, unfixed security report that matters to someone installing). `summary`: two plain sentences at most. `flags`: any of Runs scripts, Installs hooks, Adds MCP server, Uses network, Reads keys or cookies, Downloads code to install, Unpinned install, Telemetry. `reports`: `{text, url, status: open|fixed}`. `checked`: date. Never list a setup with confirmed malware, credential theft or hidden instructions to the agent. |
| `avatar` | no | Path to their GitHub avatar saved in `avatars/`. Without it, their initials show. |

To save someone's avatar (192px):

```bash
curl -sL "https://github.com/ghuser.png?size=192" -o avatars/ghuser.jpg
```

Check the file type with `file avatars/ghuser.jpg` and rename it to `.png` if it is a PNG.

## Who gets listed

Only people with a track record anyone can check. At least one of:

- a leading role at a well-known company or project (founder, CEO, core team, staff at a major lab), or
- 10k+ GitHub followers, or
- a setup repo with 10k+ stars.

Get their stats with:

```bash
gh api graphql -f query='query($l:String!){user(login:$l){followers{totalCount} createdAt contributionsCollection{contributionCalendar{totalContributions}}}}' -f l=ghuser
```

## Before adding someone

- Only list public repos the person published themselves.
- Use their own GitHub avatar, never another photo.
- Copy install commands exactly from the README.
- If someone asks to be removed, delete their line and their avatar file.

## Add a skill or directory

`skills.json`: `{"name":"skill-name","repo":"owner/repo","about":"What it does.","install":["first command","second command, if needed"]}`. Commands run in order; a plain string still works for one command. Use literal commands only, never prose addressed to an agent. If `repo` matches a person's repo, their photo and name show next to the skill.

`directories.json`: `{"name":"Site name","url":"https://…","about":"One line."}`. URLs must start with `https://`.
