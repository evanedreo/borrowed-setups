#!/usr/bin/env python3
"""Build the public site into _site/ for GitHub Pages.

- Copies index.html, data/ and avatars/.
- Fills the <!--seo--> and <!--crawl--> markers in index.html with meta tags,
  structured data and a plain list of links that search engines can read without JavaScript.
- Writes one static page per person at p/<handle>/ with the full profile.
- Writes sitemap.xml, robots.txt, llms.txt and llms-full.txt for search engines and AI tools.

Usage: python3 build.py [--base https://example.com/path/]
"""
import html
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
BASE = "https://evanedreo.github.io/borrowed-setups/"
if "--base" in sys.argv:
    BASE = sys.argv[sys.argv.index("--base") + 1].rstrip("/") + "/"
REPO_URL = "https://github.com/evanedreo/borrowed-setups"
TITLE = "Borrowed setups: Claude skills and setups from people worth learning from"
DESC = ("A directory of credible people who publish Claude skills and Claude Code setups, across coding, design, "
        "writing, marketing, product and research. Each profile shows sourced credentials, evidence that the setup "
        "helps, honest takes, a safety check and install commands. A free Claude Code plugin suggests a fitting setup "
        "while you work.")
EVL = {"independent": "Tested independently", "author": "Tested by the author", "none": "No solid test yet"}
SFL = {"clear": "No known issues", "review": "No known issues (read before installing)", "caution": "Unsafe: open security report"}

e = lambda s: html.escape(str(s or ""), quote=True)


def load(name):
    return json.loads((ROOT / "data" / name).read_text())


PEOPLE = [p for p in load("people.json") if p.get("handle")]
SKILLS = load("skills.json")
CHECKED = max((p.get("checked", "") for p in PEOPLE), default="")


def url_for(p):
    return f"{BASE}p/{p['handle']}/"


def install_list(x):
    return x if isinstance(x, list) else ([x] if x else [])


def person_ld(p):
    same = [f"https://github.com/{p['handle']}"] + [l["url"] for l in p.get("links", []) if l.get("url", "").startswith("https://")]
    return {
        "@type": "Person", "name": p["name"], "description": p.get("role", ""), "url": url_for(p),
        "image": BASE + p["avatar"] if p.get("avatar") else None, "sameAs": same,
    }


def setup_ld(p):
    return {
        "@type": "SoftwareSourceCode", "name": p.get("setup") or p["repo"], "description": p.get("about", ""),
        "codeRepository": f"https://github.com/{p['repo']}", "license": p.get("license") or None,
        "programmingLanguage": "Markdown", "author": person_ld(p),
        "keywords": ", ".join(["Claude skills", "Claude Code"] + p.get("tags", [])),
    }


def clean_ld(x):
    if isinstance(x, dict):
        return {k: clean_ld(v) for k, v in x.items() if v not in (None, "", [])}
    if isinstance(x, list):
        return [clean_ld(v) for v in x]
    return x


def ld_script(obj):
    s = json.dumps(clean_ld(obj), ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{s}</script>'


def head_tags(title, desc, url, image=None, ld=None):
    t = [
        f'<meta name="description" content="{e(desc)}">',
        f'<link rel="canonical" href="{e(url)}">',
        '<meta name="robots" content="index,follow,max-image-preview:large">',
        '<meta property="og:site_name" content="Borrowed setups">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:url" content="{e(url)}">',
        '<meta property="og:type" content="website">',
        '<meta name="twitter:card" content="summary">',
        f'<meta name="twitter:title" content="{e(title)}">',
        f'<meta name="twitter:description" content="{e(desc)}">',
        f'<link rel="alternate" type="text/plain" title="LLM summary" href="{BASE}llms.txt">',
    ]
    if image:
        t += [f'<meta property="og:image" content="{e(image)}">', f'<meta name="twitter:image" content="{e(image)}">']
    if ld:
        t.append(ld_script(ld))
    return "\n".join(t)


def build_index():
    src = (ROOT / "index.html").read_text()
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "name": "Borrowed setups", "url": BASE, "description": DESC},
            {"@type": "ItemList", "name": "Claude skills and setups from credible people",
             "numberOfItems": len(PEOPLE),
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": url_for(p), "name": f"{p['name']}: {p.get('setup', '')}"}
                                 for i, p in enumerate(PEOPLE)]},
        ],
    }
    seo = head_tags(TITLE, DESC, BASE, ld=ld)
    by_field = {}
    for p in PEOPLE:
        by_field.setdefault(p.get("field", "Coding"), []).append(p)
    crawl = [f'<section class="col"><h1>{e(TITLE)}</h1><p>{e(DESC)}</p>']
    for field, rows in by_field.items():
        crawl.append(f"<h2>{e(field)}</h2><ul>")
        for p in rows:
            crawl.append(f'<li><a href="p/{e(p["handle"])}/">{e(p["name"])}: {e(p.get("setup", ""))}</a>. {e(p.get("role", ""))}</li>')
        crawl.append("</ul>")
    crawl.append("<h2>Popular skills</h2><ul>")
    for k in SKILLS:
        crawl.append(f'<li>{e(k["name"])} (github.com/{e(k["repo"])}): {e(k.get("about", ""))}</li>')
    crawl.append("</ul></section>")
    assert "<!--seo-->" in src and "<!--crawl-->" in src, "index.html needs <!--seo--> and <!--crawl--> markers"
    src = src.replace("<title>Borrowed setups</title>", f"<title>{e(TITLE)}</title>", 1)
    src = src.replace("<!--seo-->", seo, 1).replace("<!--crawl-->", "\n".join(crawl), 1)
    (OUT / "index.html").write_text(src)


PAGE_CSS = """
:root{color-scheme:light dark;--bg:light-dark(#fff,#111112);--ink:light-dark(#18181b,#ececee);--mute:light-dark(#6b6b72,#9a9aa2);--line:light-dark(#ececee,#232326);--soft:light-dark(#f6f6f7,#1a1a1c)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:720px;margin:0 auto;padding:40px 20px 64px}a{color:inherit;text-underline-offset:3px;text-decoration-color:var(--mute)}
.top{display:flex;gap:16px;align-items:center;margin:8px 0 20px}.top img{width:72px;height:72px;border-radius:50%}
h1{font-size:28px;line-height:1.2;margin:0}h2{font-size:15px;font-weight:600;margin:32px 0 8px}.mute{color:var(--mute)}
ul{padding-left:20px}li{margin:4px 0}pre{background:var(--soft);border:1px solid var(--line);border-radius:10px;padding:12px;overflow:auto;font:13px/1.6 ui-monospace,Menlo,monospace}
.badge{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:0 10px;font-size:13px}
.cta{display:inline-block;margin-top:24px;padding:10px 16px;border-radius:10px;background:var(--ink);color:var(--bg);text-decoration:none}
footer{margin-top:48px;font-size:13px;color:var(--mute)}
"""


def person_page(p):
    ev = p.get("evidence") or {}
    sf = p.get("safety") or {}
    title = f"{p['name']}'s Claude setup: {p.get('setup', '')} | Borrowed setups"
    desc = f"{p['name']} ({p.get('role', '')}) publishes {p.get('setup', '')}. {p.get('about', '')}"[:300]
    ld = {"@context": "https://schema.org", "@type": "ProfilePage", "url": url_for(p), "name": title,
          "dateModified": p.get("checked") or None, "mainEntity": person_ld(p), "about": setup_ld(p)}
    b = [f'<p><a href="../../">Borrowed setups</a> / {e(p.get("field", ""))}</p>',
         '<div class="top">' + (f'<img src="../../{e(p["avatar"])}" alt="" width="72" height="72">' if p.get("avatar") else "")
         + f'<div><h1>{e(p["name"])}</h1><div class="mute">{e(p.get("role", ""))}</div></div></div>',
         f'<p><b>{e(p.get("setup", ""))}</b> · <a href="https://github.com/{e(p["repo"])}">github.com/{e(p["repo"])}</a>'
         + (f' · {e(p["stars"])} stars' if p.get("stars") else "") + (f' · {e(p["license"])}' if p.get("license") else "") + "</p>",
         f'<p>{e(p.get("about", ""))}</p>']
    creds = p.get("credentials", [])
    if creds:
        b.append("<h2>Why they're worth learning from</h2><ul>" + "".join(
            f'<li>{e(c["text"])}' + (f' (<a href="{e(c["url"])}">source</a>)' if c.get("url") else "") + "</li>" for c in creds) + "</ul>")
    b.append(f'<h2>Does it help?</h2><p><span class="badge">{e(EVL.get(ev.get("level", "none")))}</span> {e(ev.get("summary", ""))}</p>')
    if ev.get("items"):
        b.append("<ul>" + "".join(f'<li><a href="{e(i["url"])}">{e(i["text"])}</a></li>' for i in ev["items"]) + "</ul>")
    if sf:
        b.append(f'<h2>Safety check</h2><p><span class="badge">{e(SFL.get(sf.get("level"), "Not checked"))}</span> {e(sf.get("summary", ""))}</p>')
        if sf.get("flags"):
            b.append('<p class="mute">' + e(" · ".join(sf["flags"])) + "</p>")
        if sf.get("reports"):
            b.append("<ul>" + "".join(f'<li>{e(r["text"])} ({e(r.get("status", ""))}, <a href="{e(r["url"])}">link</a>)</li>' for r in sf["reports"]) + "</ul>")
    takes = p.get("takes", [])
    if takes:
        b.append("<h2>What people say</h2><ul>" + "".join(
            f'<li>{"In favour" if t["side"] == "for" else "Critical"}: {e(t["text"])} (<a href="{e(t["url"])}">{e(t.get("who", "source"))}</a>)</li>' for t in takes)
            + '</ul><p class="mute">Paraphrased from public discussion. Opinions are the sources\' own.</p>')
    if p.get("skills"):
        b.append("<h2>What's inside</h2><p>" + e(", ".join(p["skills"])) + "</p>")
    cmds = install_list(p.get("install"))
    if cmds:
        b.append("<h2>Install</h2><pre>" + e("\n".join(cmds)) + '</pre><p class="mute">Copied from the README; some lines may be alternatives. Read the repo before installing.</p>')
    if p.get("press"):
        b.append("<h2>Seen in</h2><ul>" + "".join(
            f'<li><a href="{e(x["url"])}">{e(x["title"])}</a> <span class="mute">{e(x.get("outlet", ""))} {e(x.get("date", ""))}</span></li>' for x in p["press"][:8]) + "</ul>")
    b.append(f'<a class="cta" href="../../#{e(p["handle"])}">Open in the directory</a>')
    b.append(f'<footer>Independent directory, not affiliated with Anthropic or anyone listed. Checked {e(p.get("checked", ""))}. '
             f'Listed and want changes or removal? <a href="{REPO_URL}/issues/new?title=Remove+or+correct+{e(p["handle"])}">Open an issue</a>. <a href="../../#legal">Terms and privacy</a>.</footer>')
    doc = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
           f"<title>{e(title)}</title>\n<link rel=\"icon\" href=\"../../favicon.svg\" type=\"image/svg+xml\"><link rel=\"apple-touch-icon\" href=\"../../apple-touch-icon.png\">\n{head_tags(title, desc, url_for(p), BASE + p['avatar'] if p.get('avatar') else None, ld)}"
           f"<style>{PAGE_CSS}</style></head><body><main>{''.join(b)}</main></body></html>")
    d = OUT / "p" / p["handle"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(doc)


def llms():
    lines = ["# Borrowed setups", "", f"> {DESC}", "",
             "Each person is listed because of a checkable track record (a leading role, 10k+ GitHub followers, or a setup with 10k+ stars). "
             "Evidence levels: tested independently, tested by the author, or no solid test yet. Stars measure popularity, not proof.", "",
             "## People and setups", ""]
    for p in PEOPLE:
        ev = (p.get("evidence") or {}).get("level", "none")
        lines.append(f"- [{p['name']}: {p.get('setup', '')}]({url_for(p)}): {p.get('role', '')}. {p.get('about', '')} Evidence: {EVL[ev]}.")
    lines += ["", "## Claude Code plugin", "",
              "A free plugin (https://github.com/evanedreo/borrowed-setups-plugin) brings this directory into Claude Code. "
              "When you ask Claude to do something a listed setup is built for, Claude finishes the task and adds a short tip "
              "suggesting it. You can also ask directly, for example \"is there a skill for pitch decks?\". Matching runs on "
              "your computer; it never suggests a setup with an open security report and never installs anything. Install: "
              "`claude plugin marketplace add evanedreo/borrowed-setups-plugin && claude plugin install borrowed-setups@borrowed-setups` in a terminal, then start a new Claude Code session.",
              f"Details: {BASE}#plugin"]
    lines += ["", "## Popular skills", ""]
    for k in SKILLS:
        lines.append(f"- {k['name']} (https://github.com/{k['repo']}): {k.get('about', '')}")
    lines += ["", "## Optional", "", f"- [Full profiles in one file]({BASE}llms-full.txt)", f"- [Raw data (JSON)]({BASE}data/people.json)",
              f"- [Claude Code plugin that suggests setups](https://github.com/evanedreo/borrowed-setups-plugin)"]
    (OUT / "llms.txt").write_text("\n".join(lines) + "\n")
    full = ["# Borrowed setups: full profiles", "", DESC, ""]
    for p in PEOPLE:
        ev = p.get("evidence") or {}
        sf = p.get("safety") or {}
        full += [f"## {p['name']}: {p.get('setup', '')}", "", f"URL: {url_for(p)}", f"Repo: https://github.com/{p['repo']}",
                 f"Who: {p.get('role', '')}", f"Field: {p.get('field', '')}", f"About: {p.get('about', '')}",
                 "Credentials: " + "; ".join(c["text"] for c in p.get("credentials", [])),
                 f"Evidence: {EVL[ev.get('level', 'none')]}. {ev.get('summary', '')}"]
        if sf:
            full.append(f"Safety: {SFL.get(sf.get('level'), 'Not checked')}. {sf.get('summary', '')}")
        for t in p.get("takes", []):
            full.append(f"{'In favour' if t['side'] == 'for' else 'Critical'}: {t['text']} ({t['url']})")
        cmds = install_list(p.get("install"))
        if cmds:
            full.append("Install: " + " | ".join(cmds))
        full.append("")
    (OUT / "llms-full.txt").write_text("\n".join(full))


def sitemap():
    urls = [(BASE, CHECKED)] + [(url_for(p), p.get("checked", "")) for p in PEOPLE]
    body = "".join(f"<url><loc>{e(u)}</loc>" + (f"<lastmod>{e(d)}</lastmod>" if d else "") + "</url>" for u, d in urls)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n')
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "data", OUT / "data", ignore=shutil.ignore_patterns("*.md"))
    shutil.copytree(ROOT / "avatars", OUT / "avatars")
    for f in ("favicon.svg", "apple-touch-icon.png"):
        shutil.copy(ROOT / f, OUT / f)
    (OUT / ".nojekyll").write_text("")
    build_index()
    for p in PEOPLE:
        person_page(p)
    llms()
    sitemap()
    print(f"Built {len(PEOPLE)} profile pages into {OUT.name}/ for {BASE}")


if __name__ == "__main__":
    main()
