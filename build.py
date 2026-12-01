#!/usr/bin/env python3
"""Builds the Cake News website into the public/ folder.

Stories live in content/posts/*.md, pages in content/pages/*.md.
Each file starts with a short settings block between --- lines.
Run:  python3 build.py
"""
import datetime as dt
import html
import pathlib
import shutil

import markdown
import yaml

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "public"

SITE = {
    "name": "Cake News",
    "url": "https://www.cakenews.co.uk",
    "description": "News, tips and inspiration for UK cake professionals.",
    "instagram": "https://www.instagram.com/hellocakenews/",
}

SECTIONS = [
    ("industry-news", "Industry News", "Business news, brands, suppliers and rules that affect cake makers."),
    ("new-products", "New Products", "New tools, colours, ingredients and equipment."),
    ("events", "Events & Shows", "Cake shows, sugarcraft exhibitions, classes and demos."),
    ("competitions", "Competitions", "Competitions open for entry, closing dates and winners."),
    ("trends", "Trends", "The styles and techniques cake makers are talking about."),
    ("business-tips", "Business Tips", "Practical advice for running a cake business."),
]
SECTION_NAME = {s: n for s, n, _ in SECTIONS}
HOME_ROWS = ["new-products", "events", "business-tips"]

LOGO = ('<svg role="img" aria-label="Cake News" width="48" height="48" viewBox="0 0 120 120">'
        '<circle cx="60" cy="60" r="60" fill="#A12A4E"/><g transform="translate(0 -11)">'
        '<text x="60" y="76" text-anchor="middle" font-family="\'DM Serif Display\', Georgia, serif" font-size="46" fill="#FFF7F9">CN</text>'
        '<rect x="24" y="81" width="72" height="6" rx="3" fill="#F3C4D2"/>'
        '<path d="M53 87 Q60 89 67 87 L64 97 Q60 98.5 56 97 Z" fill="#F3C4D2"/>'
        '<rect x="46" y="96" width="28" height="6" rx="3" fill="#F3C4D2"/></g></svg>')
INSTA_ICON = ('<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
              'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="5"/>'
              '<circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="0.8" fill="currentColor"/></svg>')

e = html.escape


def read_md(path):
    text = path.read_text(encoding="utf-8")
    meta, body = {}, text
    if text.startswith("---"):
        _, front, body = text.split("---", 2)
        meta = yaml.safe_load(front) or {}
    meta["html"] = markdown.markdown(body.strip(), extensions=["extra"])
    meta["slug"] = meta.get("slug") or path.stem
    return meta


def nice_date(d):
    return f"{d.day} {d.strftime('%b %Y')}"


def load_posts():
    posts = []
    for p in sorted((ROOT / "content/posts").glob("*.md")):
        m = read_md(p)
        if m.get("draft"):
            continue
        d = m.get("date")
        m["date"] = d if isinstance(d, dt.date) else dt.date.fromisoformat(str(d))
        m["url"] = f"/news/{m['slug']}/"
        m["section_name"] = SECTION_NAME.get(m.get("section"), "News")
        posts.append(m)
    posts.sort(key=lambda m: (m["date"], m.get("priority", 0)), reverse=True)
    return posts


def img(m, cls="ph"):
    if m.get("image"):
        return f'<div class="{cls}"><img src="{e(m["image"])}" alt="{e(m.get("image_alt", ""))}" loading="lazy"></div>'
    return f'<div class="{cls}" aria-hidden="true"></div>'


def layout(title, body, active="", description=None, path="/"):
    nav = [("/", "Home", "home")] + [(f"/{s}/", n, s) for s, n, _ in SECTIONS] + [("/about/", "About", "about")]
    nav_html = "".join(
        f'<a href="{u}"{" class=\"on\" aria-current=\"page\"" if k == active else ""}>{e(n)}</a>' for u, n, k in nav)
    insta = (f'<a class="icon-link" href="{e(SITE["instagram"])}" aria-label="Cake News on Instagram">{INSTA_ICON}</a>'
             if SITE["instagram"] else "")
    insta_foot = (f'<a href="{e(SITE["instagram"])}">Instagram @hellocakenews</a>' if SITE["instagram"] else "")
    full_title = f"{title} | {SITE['name']}" if title != SITE["name"] else f"{SITE['name']}: {SITE['description']}"
    desc = description or SITE["description"]
    year = dt.date.today().year
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE['url']}{path}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:site_name" content="{SITE['name']}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <div class="topbar">
      <a class="brand" href="/"><span class="brand-mark">{LOGO}</span><span class="brand-name">Cake News</span></a>
      <div class="top-actions">{insta}<a class="btn" href="/#newsletter">Get the weekly round-up</a></div>
    </div>
    <nav class="nav" aria-label="Main menu">{nav_html}</nav>
  </div>
</header>
<main id="main"><div class="wrap">
{body}
</div></main>
<footer class="site-footer">
  <div class="wrap foot">
    <span>&copy; {year} Cake News &middot; www.cakenews.co.uk</span>
    <nav aria-label="Footer"><a href="/about/">About</a><a href="/about/#advertise">Advertise</a>{insta_foot}</nav>
  </div>
</footer>
</body>
</html>
"""


def signup_block():
    return """<section class="signup" id="newsletter">
  <h2>The weekly round-up</h2>
  <p>A short email each week with the cake industry stories that matter, linking back to the full news here. Sign-ups open soon.</p>
</section>"""


def ad_block():
    return """<aside class="ad" aria-label="Advertising">
  <strong>Advertise with Cake News</strong>
  Reach cake makers and sugarcraft professionals. <a href="/about/#advertise">Find out more</a>
</aside>"""


def card(m):
    summary = f"<p>{e(m['summary'])}</p>" if m.get("summary") else ""
    return (f'<a class="card" href="{m["url"]}">{img(m)}<span class="kicker">{e(m["section_name"])}</span>'
            f'<span class="t">{e(m["title"])}</span>{summary}<span class="meta">{nice_date(m["date"])}</span></a>')


def home(posts):
    if not posts:
        chips = "".join(f'<a href="/{s}/">{e(n)}</a>' for s, n, _ in SECTIONS)
        body = f"""<div class="stack">
<section class="welcome">
  <h1>Cake industry news, all in one place</h1>
  <p>News, tips and inspiration for UK cake professionals: new products, shows and events, competitions, trends and business advice from around the world. The first weekly round-up is on its way.</p>
  <div class="chips">{chips}</div>
</section>
{signup_block()}
</div>"""
        return layout(SITE["name"], body, "home")

    lead, rest = posts[0], posts[1:]
    latest = "".join(
        f'<a href="{m["url"]}">{img(m)}<span><span class="kicker">{e(m["section_name"])}</span>'
        f'<span class="t">{e(m["title"])}</span><span class="meta">{nice_date(m["date"])}</span></span></a>'
        for m in rest[:4])
    latest_html = f'<div class="latest"><h2>Latest</h2>{latest}</div>' if latest else ""
    rows = []
    for s in HOME_ROWS:
        items = [m for m in posts if m.get("section") == s and m is not lead][:4]
        if items:
            rows.append(f'<section><div class="row-head"><h2>{e(SECTION_NAME[s])}</h2><a href="/{s}/">See all</a></div>'
                        f'<div class="grid">{"".join(card(m) for m in items)}</div></section>')
    summary = f"<p>{e(lead['summary'])}</p>" if lead.get("summary") else ""
    body = f"""<div class="stack">
<section class="lead">
  <a class="lead-main" href="{lead['url']}">{img(lead)}<span class="label" style="align-self:flex-start">{e(lead['section_name'])}</span>
  <h1>{e(lead['title'])}</h1>{summary}<span class="meta">{nice_date(lead['date'])}</span></a>
  {latest_html}
</section>
{ad_block()}
{''.join(rows)}
{signup_block()}
</div>"""
    return layout(SITE["name"], body, "home")


def section_page(slug, name, intro, posts):
    items = [m for m in posts if m.get("section") == slug]
    grid = f'<div class="grid">{"".join(card(m) for m in items)}</div>' if items else \
        '<p class="empty">Stories for this section are coming soon.</p>'
    body = f'<h1 class="page-title">{e(name)}</h1><p class="page-intro">{e(intro)}</p>{grid}'
    return layout(name, body, slug, intro, f"/{slug}/")


def post_page(m):
    hero = ""
    if m.get("image"):
        hero = img(m, "ph hero")
        if m.get("image_credit"):
            credit = e(m["image_credit"])
            if m.get("image_credit_url"):
                credit = f'<a href="{e(m["image_credit_url"])}" rel="noopener">{credit}</a>'
            hero += f'<p class="credit">{credit}</p>'
    src = ""
    if m.get("source_url"):
        src = (f'<p class="source">Read the original: <a href="{e(m["source_url"])}" rel="noopener">'
               f'{e(m.get("source_name") or m["source_url"])}</a></p>')
    standfirst = f'<p class="standfirst">{e(m["summary"])}</p>' if m.get("summary") else ""
    body = f"""<article class="article">
<span class="label">{e(m['section_name'])}</span>
<h1>{e(m['title'])}</h1>{standfirst}<p class="meta">{nice_date(m['date'])}</p>
{hero}<div class="body">{m['html']}</div>{src}
</article>"""
    return layout(m["title"], body, m.get("section", ""), m.get("summary"), m["url"])


def plain_page(m):
    body = f'<article class="article"><h1>{e(m["title"])}</h1><div class="body">{m["html"]}</div></article>'
    return layout(m["title"], body, m["slug"], m.get("summary"), f"/{m['slug']}/")


def write(rel, text):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    posts = load_posts()
    write("index.html", home(posts))
    urls = ["/"]
    for s, n, intro in SECTIONS:
        write(f"{s}/index.html", section_page(s, n, intro, posts))
        urls.append(f"/{s}/")
    for m in posts:
        write(f"news/{m['slug']}/index.html", post_page(m))
        urls.append(m["url"])
    for p in sorted((ROOT / "content/pages").glob("*.md")):
        m = read_md(p)
        write(f"{m['slug']}/index.html", plain_page(m))
        urls.append(f"/{m['slug']}/")
    write("404.html", layout("Page not found", '<div class="welcome"><h1>Page not found</h1>'
                             '<p>Sorry, that page has moved or no longer exists. <a href="/">Go to the homepage</a>.</p></div>'))
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
          + "".join(f"<url><loc>{SITE['url']}{u}</loc></url>" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE['url']}/sitemap.xml\n")
    print(f"Built {len(posts)} stories and {len(urls)} pages into public/")


if __name__ == "__main__":
    main()
