"""Content writer module using Claude API in F&R brand voice."""

import os
from pathlib import Path

import anthropic


BRAND_VOICE_PATH = Path(__file__).parent.parent / "brand_voice.md"


def load_brand_voice() -> str:
    """Load the brand voice guide."""
    return BRAND_VOICE_PATH.read_text()


def write_blog_post(keyword: str, competitor_insights: dict = None, faq_questions: list[str] = None) -> dict:
    """Write a blog post targeting the given keyword.

    Args:
        keyword: Target keyword for the post.
        competitor_insights: Optional competitor analysis data.
        faq_questions: Optional list of FAQ questions to answer.

    Returns:
        Dict with title, description, tags, and content.
    """
    return _generate_content(keyword, "blog", competitor_insights, faq_questions)


def write_service_page(keyword: str, competitor_insights: dict = None, faq_questions: list[str] = None) -> dict:
    """Write a service page targeting the given keyword.

    Args:
        keyword: Target keyword for the page.
        competitor_insights: Optional competitor analysis data.
        faq_questions: Optional list of FAQ questions to answer.

    Returns:
        Dict with title, description, tags, and content.
    """
    return _generate_content(keyword, "service_page", competitor_insights, faq_questions)


def _generate_content(keyword: str, content_type: str, competitor_insights: dict = None, faq_questions: list[str] = None) -> dict:
    """Generate content using Claude API."""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    brand_voice = load_brand_voice()

    if content_type == "blog":
        word_range = "800-1200"
        type_label = "blog post"
    else:
        word_range = "600-900"
        type_label = "service page"

    # Build context about competitors
    competitor_context = ""
    if competitor_insights:
        themes = competitor_insights.get("common_themes", [])
        gaps = competitor_insights.get("content_gap_opportunities", [])
        if themes:
            competitor_context += f"\nCompetitor themes to match or beat: {', '.join(themes)}"
        if gaps:
            competitor_context += f"\nContent gaps to exploit (competitors aren't covering these well): {', '.join(gaps)}"

    # Build FAQ section
    faq_context = ""
    if faq_questions:
        faq_context = f"\nInclude these questions in the FAQ section:\n" + "\n".join(f"- {q}" for q in faq_questions[:3])
    else:
        faq_context = "\nWrite 3 relevant FAQ questions and answers based on what homeowners in Acadiana would ask."

    system_prompt = f"""You are a content writer for F&R Air Conditioning in Abbeville, Louisiana.

{brand_voice}

You write SEO-optimized content that sounds natural, helpful, and authentically local to Acadiana.
Never keyword-stuff. Use the target keyword naturally 3-5 times throughout the content.
Always write in a warm, knowledgeable tone — like a trusted neighbor who happens to be an HVAC expert."""

    user_prompt = f"""Write a {type_label} targeting the keyword: "{keyword}"

Requirements:
- Word count: {word_range} words
- Structure: H1 title → engaging intro (2-3 sentences) → 3-4 H2 sections → FAQ section (3 questions with answers) → CTA
- Include specific references to Abbeville, Acadiana, and surrounding parishes
- Include at least one Louisiana-specific reference (humidity, hurricane season, summer heat, etc.)
- End with the standard F&R CTA (phone number and contact form mention)
- Write in markdown format
{competitor_context}
{faq_context}

Return your response in this exact format:

TITLE: [The H1 title for this page]
DESCRIPTION: [A 150-160 character meta description including the target keyword]
TAGS: [comma-separated lowercase tags, e.g. hvac, ac-repair, abbeville]

---CONTENT---
[The full markdown content starting with the H1 heading]"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )

    return _parse_response(response.content[0].text)


def _parse_response(text: str) -> dict:
    """Parse the structured response from Claude into components."""
    # Split metadata from content
    parts = text.split("---CONTENT---")

    if len(parts) != 2:
        # Fallback: treat entire response as content
        return {
            "title": "Untitled",
            "description": "",
            "tags": ["hvac"],
            "content": text.strip(),
        }

    metadata = parts[0].strip()
    content = parts[1].strip()

    # Parse metadata lines
    title = ""
    description = ""
    tags = []

    for line in metadata.split("\n"):
        line = line.strip()
        if line.startswith("TITLE:"):
            title = line[6:].strip().strip('"')
        elif line.startswith("DESCRIPTION:"):
            description = line[12:].strip().strip('"')
        elif line.startswith("TAGS:"):
            tags_str = line[5:].strip()
            tags = [t.strip().strip('"') for t in tags_str.split(",")]

    return {
        "title": title,
        "description": description,
        "tags": tags,
        "content": content,
    }
