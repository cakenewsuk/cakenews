# Cake News

The website for www.cakenews.co.uk: news, tips and inspiration for UK cake professionals.

## How it works

- Stories are in `content/posts/`, one file each. Pages such as About are in `content/pages/`.
- `python3 build.py` turns them into the finished website in `public/`.
- Cloudflare Pages publishes the `public/` folder whenever this repository changes.

## Adding a story

Create `content/posts/YYYY-MM-DD-short-name.md`:

```
---
title: Headline
date: 2026-12-07
section: new-products   # industry-news, new-products, events, competitions, trends, business-tips
summary: One or two sentences for the homepage.
image: /images/example.jpg        # optional
image_alt: What the photo shows    # optional
image_credit: Photo: Kate Sartorius Cake Design   # optional
source_name: Where the story came from
source_url: https://...
---

The story, written in our own words.
```

Add `draft: true` to keep a story off the site. Then run `python3 build.py` and commit both the story and `public/`.
