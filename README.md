# Borrowed setups

A directory of credible people who publish Claude skills and Claude Code setups: coding, design, writing, marketing, product, research and more. Each profile shows sourced credentials, evidence that the setup helps, honest takes, a safety check and the install commands.

Live site: https://evanedreo.github.io/borrowed-setups/

## How it works

- `index.html` is the whole app. It reads `data/people.json`, `data/skills.json` and `data/directories.json`.
- `build.py` builds the public site into `_site/`: SEO tags, one static page per person, `sitemap.xml`, `robots.txt`, `llms.txt` and `llms-full.txt`.
- A GitHub Action runs the build and deploys to GitHub Pages on every push to `main`.
- Two daily GitHub Actions keep it fresh: one updates GitHub stats directly; the other (Claude) proposes news, new people and new skills in a pull request, reviews it, and nothing goes live until it is merged.

See `data/README.md` for every field and the listing bar.

## Suggest or remove a listing

Open an issue, or use the form on the site. If you're listed and would rather not be, open an issue and it will be taken down.

## Plugin

[borrowed-setups-plugin](https://github.com/evanedreo/borrowed-setups-plugin) lets Claude Code suggest setups from this directory while you work.

Not affiliated with Anthropic or anyone listed. Each setup belongs to its author; follow its license.
