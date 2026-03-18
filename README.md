# F&R Air Conditioning Content Engine

Automated SEO content generator for [fandrac.com](https://fandrac.com) — produces publish-ready Astro blog posts and service pages in the F&R brand voice.

## What it does

1. **Keyword Research** — Uses Tavily to find high-intent HVAC keywords for Abbeville, Lafayette, and the Acadiana region
2. **Competitor Analysis** — Researches what top HVAC competitors are ranking for and identifies content gaps
3. **Content Writing** — Uses Claude to write SEO-optimized content in F&R's authentic local voice
4. **Formatting** — Outputs valid Astro MDX files with frontmatter, ready to drop into the fandrac.com blog

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Fill in your API keys in .env
```

## Usage

```bash
# Research keywords and generate 3 blog posts
python generate.py --count 3 --type blog

# Generate for a specific keyword
python generate.py --keyword "AC repair Abbeville LA" --type blog

# Generate a service page
python generate.py --keyword "HVAC installation Lafayette LA" --type service_page

# Skip Tavily research (use keyword directly, still uses Claude for writing)
python generate.py --keyword "AC maintenance tips" --type blog --skip-research
```

## Output

Generated content lands in `output/` as `.mdx` files with Astro-compatible frontmatter:

```mdx
---
title: "AC Repair in Abbeville, LA — What to Expect"
description: "Need AC repair in Abbeville? F&R Air Conditioning..."
pubDate: 2026-03-18
tags: ["hvac", "ac-repair", "abbeville"]
---

# AC Repair in Abbeville, LA — What to Expect
...
```

## Project Structure

```
├── generate.py              # Main CLI
├── modules/
│   ├── keyword_research.py  # Tavily keyword research
│   ├── competitor_analysis.py  # Competitor content analysis
│   ├── writer.py            # Claude content writer
│   └── formatter.py         # Astro MDX formatter
├── brand_voice.md           # F&R brand voice guide
├── output/                  # Generated content
└── requirements.txt
```

## Brand Voice

See `brand_voice.md` for the full voice guide. Key points:
- Family-owned since the 1970s in Abbeville, LA
- Friendly, trustworthy, not corporate
- Local references: humidity, crawfish season, LSU, hurricane prep
- Serving all of Acadiana: Lafayette, Iberia, Vermilion, Acadia, St. Martin parishes
