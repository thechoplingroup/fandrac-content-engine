"""Formatter module — converts content to Astro MDX format."""

import re
from datetime import date
from pathlib import Path


OUTPUT_DIR = Path(__file__).parent.parent / "output"


def format_as_mdx(content_data: dict, pub_date: date = None) -> str:
    """Format content data as an Astro MDX file.

    Args:
        content_data: Dict with title, description, tags, and content.
        pub_date: Publication date (defaults to today).

    Returns:
        Complete MDX file content as a string.
    """
    if pub_date is None:
        pub_date = date.today()

    title = content_data["title"].replace('"', '\\"')
    description = content_data["description"].replace('"', '\\"')
    tags = content_data.get("tags", ["hvac"])
    tags_yaml = ", ".join(f'"{t}"' for t in tags)

    frontmatter = f"""---
title: "{title}"
description: "{description}"
pubDate: {pub_date.isoformat()}
tags: [{tags_yaml}]
---"""

    content = content_data["content"]

    return f"{frontmatter}\n\n{content}\n"


def save_mdx(content_data: dict, filename: str = None, pub_date: date = None) -> Path:
    """Format and save content as an MDX file in the output directory.

    Args:
        content_data: Dict with title, description, tags, and content.
        filename: Optional filename (without extension). Auto-generated from title if not provided.
        pub_date: Publication date (defaults to today).

    Returns:
        Path to the saved file.
    """
    OUTPUT_DIR.mkdir(exist_ok=True)

    if filename is None:
        filename = slugify(content_data["title"])

    mdx_content = format_as_mdx(content_data, pub_date)
    filepath = OUTPUT_DIR / f"{filename}.mdx"
    filepath.write_text(mdx_content)

    return filepath


def slugify(text: str) -> str:
    """Convert text to a URL-friendly slug."""
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    text = text.strip("-")
    return text
