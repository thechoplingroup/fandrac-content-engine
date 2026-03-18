"""Competitor analysis module — research what top HVAC competitors rank for."""

import os
from tavily import TavilyClient


KNOWN_COMPETITORS = [
    "acadianacomfort.com",
    "lafayetteac.com",
    "alltemp-la.com",
]


def analyze_competitors(keyword: str) -> dict:
    """Analyze competitor content for a given keyword.

    Args:
        keyword: The target keyword to analyze competitors for.

    Returns:
        Dict with competitor insights.
    """
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

    try:
        result = client.search(
            query=keyword,
            search_depth="advanced",
            max_results=10,
            include_answer=True,
        )
    except Exception as e:
        print(f"  Warning: Competitor analysis failed for '{keyword}': {e}")
        return _empty_analysis()

    results_list = result.get("results", [])

    # Identify competitor pages
    competitor_pages = []
    local_competitors = []
    national_directories = []

    for r in results_list:
        url = r.get("url", "")
        title = r.get("title", "")
        snippet = r.get("content", "")[:300]

        entry = {"url": url, "title": title, "snippet": snippet}

        if any(c in url for c in KNOWN_COMPETITORS):
            competitor_pages.append(entry)
        elif any(d in url for d in ["yelp.com", "homeadvisor.com", "angi.com", "thumbtack.com", "bbb.org"]):
            national_directories.append(entry)
        elif "louisiana" in url.lower() or "lafayette" in url.lower() or "acadiana" in url.lower():
            local_competitors.append(entry)

    # Extract common themes from top results
    all_content = " ".join(r.get("content", "") for r in results_list[:5])
    themes = _extract_themes(all_content)

    return {
        "keyword": keyword,
        "total_results_analyzed": len(results_list),
        "known_competitors": competitor_pages,
        "local_competitors": local_competitors,
        "national_directories": national_directories,
        "common_themes": themes,
        "content_gap_opportunities": _find_gaps(results_list),
        "answer_summary": result.get("answer", "")[:300],
    }


def _extract_themes(content: str) -> list[str]:
    """Extract common themes from competitor content."""
    theme_keywords = {
        "24/7 emergency service": ["24/7", "emergency", "after hours"],
        "free estimates": ["free estimate", "free quote", "no obligation"],
        "licensed and insured": ["licensed", "insured", "certified"],
        "energy efficiency": ["energy efficient", "seer", "energy saving", "utility bill"],
        "financing available": ["financing", "payment plan", "affordable"],
        "local/family owned": ["family owned", "locally owned", "local"],
        "satisfaction guarantee": ["guarantee", "satisfaction", "warranty"],
        "maintenance plans": ["maintenance plan", "tune-up", "annual service"],
    }

    content_lower = content.lower()
    found = []
    for theme, signals in theme_keywords.items():
        if any(s in content_lower for s in signals):
            found.append(theme)

    return found


def _find_gaps(results: list) -> list[str]:
    """Identify content gaps — things competitors aren't covering well."""
    all_content = " ".join(r.get("content", "") for r in results).lower()

    gap_topics = []
    checks = {
        "Louisiana humidity-specific advice": ["louisiana humidity", "gulf coast humidity", "humid climate"],
        "Hurricane/storm preparation": ["hurricane", "storm prep", "power outage"],
        "Local parish-specific content": ["vermilion parish", "iberia parish", "acadia parish"],
        "Crawfish season / local culture tie-ins": ["crawfish", "cajun", "acadiana culture"],
        "Cost transparency for the area": ["cost in louisiana", "price range", "how much does"],
    }

    for topic, signals in checks.items():
        if not any(s in all_content for s in signals):
            gap_topics.append(topic)

    return gap_topics


def _empty_analysis() -> dict:
    """Return empty analysis structure."""
    return {
        "keyword": "",
        "total_results_analyzed": 0,
        "known_competitors": [],
        "local_competitors": [],
        "national_directories": [],
        "common_themes": [],
        "content_gap_opportunities": [],
        "answer_summary": "",
    }
