#!/usr/bin/env python3
"""F&R Air Conditioning Content Engine — SEO content generator for fandrac.com."""

import os
import sys
from pathlib import Path

import click
from dotenv import load_dotenv

from modules.keyword_research import research_keywords, research_questions, get_keyword_for_topic
from modules.competitor_analysis import analyze_competitors
from modules.writer import write_blog_post, write_service_page
from modules.formatter import save_mdx

load_dotenv()


def check_env():
    """Verify required environment variables are set."""
    missing = []
    if not os.environ.get("ANTHROPIC_API_KEY"):
        missing.append("ANTHROPIC_API_KEY")
    if not os.environ.get("TAVILY_API_KEY"):
        missing.append("TAVILY_API_KEY")
    if missing:
        click.echo(f"Error: Missing environment variables: {', '.join(missing)}")
        click.echo("Copy .env.example to .env and fill in your API keys.")
        sys.exit(1)


@click.command()
@click.option("--count", default=1, help="Number of pieces to generate.")
@click.option("--type", "content_type", type=click.Choice(["blog", "service_page"]), default="blog", help="Content type.")
@click.option("--keyword", default=None, help="Specific keyword to target.")
@click.option("--skip-research", is_flag=True, help="Skip Tavily research (use keyword directly).")
def main(count: int, content_type: str, keyword: str, skip_research: bool):
    """Generate SEO content for F&R Air Conditioning."""
    check_env()

    click.echo("=" * 60)
    click.echo("  F&R Air Conditioning Content Engine")
    click.echo("  Generating publish-ready content for fandrac.com")
    click.echo("=" * 60)

    if keyword:
        # Single keyword mode
        keywords = [get_keyword_for_topic(keyword)]
        keywords[0]["content_type"] = content_type
    elif skip_research:
        click.echo("Error: --skip-research requires --keyword")
        sys.exit(1)
    else:
        # Research mode
        click.echo(f"\n[1/4] Researching HVAC keywords for Acadiana...")
        keywords = research_keywords(count=count)
        click.echo(f"  Found {len(keywords)} keyword opportunities")

    generated = []
    total = min(count, len(keywords))

    for i, kw in enumerate(keywords[:total], 1):
        target = kw["keyword"]
        ctype = kw.get("content_type", content_type)

        click.echo(f"\n[{i}/{total}] Processing: \"{target}\"")

        # Competitor analysis
        competitor_insights = None
        if not skip_research:
            click.echo(f"  Analyzing competitors...")
            competitor_insights = analyze_competitors(target)
            themes = competitor_insights.get("common_themes", [])
            if themes:
                click.echo(f"  Competitor themes: {', '.join(themes[:3])}")

        # Research FAQ questions
        faq_questions = None
        if not skip_research:
            click.echo(f"  Finding FAQ questions...")
            faq_questions = research_questions(target)
            if faq_questions:
                click.echo(f"  Found {len(faq_questions)} FAQ questions")

        # Write content
        click.echo(f"  Writing {ctype.replace('_', ' ')}...")
        if ctype == "service_page":
            content_data = write_service_page(target, competitor_insights, faq_questions)
        else:
            content_data = write_blog_post(target, competitor_insights, faq_questions)

        # Save as MDX
        filepath = save_mdx(content_data)
        click.echo(f"  Saved: {filepath}")
        generated.append({"keyword": target, "title": content_data["title"], "file": str(filepath)})

    # Summary
    click.echo("\n" + "=" * 60)
    click.echo(f"  Generated {len(generated)} piece(s) of content:")
    for g in generated:
        click.echo(f"  - {g['title']}")
        click.echo(f"    → {g['file']}")
    click.echo("=" * 60)


if __name__ == "__main__":
    main()
