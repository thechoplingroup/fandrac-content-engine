"""Keyword research module using Tavily API for HVAC keywords in Acadiana."""

import os
import json
from tavily import TavilyClient


SEED_KEYWORDS = [
    "AC repair {city} LA",
    "HVAC installation {city} LA",
    "air conditioning service {city} Louisiana",
    "furnace repair {city} LA",
    "AC replacement {city} LA",
    "emergency AC repair {city} LA",
    "HVAC maintenance {city} LA",
    "ductwork repair {city} LA",
    "central air installation {city} LA",
    "heat pump repair {city} LA",
]

CITIES = ["Abbeville", "Lafayette", "New Iberia", "Crowley", "Breaux Bridge", "Rayne", "Kaplan", "Erath"]

SEASONAL_TOPICS = [
    "prepare HVAC for Louisiana summer heat",
    "hurricane season AC preparation Louisiana",
    "Louisiana humidity and air conditioning tips",
    "when to replace AC unit South Louisiana",
    "energy efficient cooling tips Louisiana summer",
    "HVAC maintenance before crawfish season",
    "AC not cooling enough Louisiana heat",
    "signs AC unit needs replacement",
    "best thermostat settings Louisiana humidity",
    "indoor air quality Louisiana humid climate",
]


def research_keywords(count: int = 10, topic: str = None) -> list[dict]:
    """Research HVAC keywords for Acadiana using Tavily.

    Args:
        count: Number of keyword opportunities to return.
        topic: Optional specific topic to research.

    Returns:
        List of keyword opportunity dicts.
    """
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    opportunities = []

    if topic:
        queries = [topic]
    else:
        # Mix of local service keywords and seasonal content
        queries = []
        for seed in SEED_KEYWORDS[:3]:
            for city in CITIES[:3]:
                queries.append(seed.format(city=city))
        queries.extend(SEASONAL_TOPICS[:5])

    for query in queries:
        if len(opportunities) >= count:
            break

        try:
            result = client.search(
                query=query,
                search_depth="advanced",
                max_results=5,
                include_answer=True,
            )

            # Analyze results to identify content opportunities
            opp = _analyze_search_results(query, result)
            if opp:
                opportunities.append(opp)

        except Exception as e:
            print(f"  Warning: Search failed for '{query}': {e}")
            continue

    return opportunities[:count]


def research_questions(keyword: str) -> list[str]:
    """Find 'People Also Ask' style questions for a keyword.

    Args:
        keyword: The target keyword to find questions for.

    Returns:
        List of question strings.
    """
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

    queries = [
        f"{keyword} questions homeowners ask",
        f"what to know about {keyword}",
        f"{keyword} FAQ",
    ]

    questions = []
    for query in queries:
        try:
            result = client.search(query=query, search_depth="basic", max_results=3, include_answer=True)
            # Extract questions from the answer
            answer = result.get("answer", "")
            for line in answer.split("\n"):
                line = line.strip().strip("-•*").strip()
                if line.endswith("?") and len(line) > 20:
                    questions.append(line)
        except Exception:
            continue

    # Deduplicate while preserving order
    seen = set()
    unique = []
    for q in questions:
        q_lower = q.lower()
        if q_lower not in seen:
            seen.add(q_lower)
            unique.append(q)

    return unique[:5]


def _analyze_search_results(query: str, result: dict) -> dict | None:
    """Analyze Tavily search results to create a keyword opportunity."""
    results_list = result.get("results", [])
    if not results_list:
        return None

    # Determine content type based on query intent
    service_signals = ["repair", "installation", "replacement", "service", "emergency"]
    is_service = any(s in query.lower() for s in service_signals)

    # Estimate difficulty based on competition
    num_results = len(results_list)
    has_big_brands = any(
        domain in r.get("url", "")
        for r in results_list
        for domain in ["yelp.com", "homeadvisor.com", "angi.com", "thumbtack.com"]
    )

    if has_big_brands and num_results >= 5:
        difficulty = "high"
    elif has_big_brands:
        difficulty = "medium"
    else:
        difficulty = "low"

    return {
        "keyword": query,
        "intent": "transactional" if is_service else "informational",
        "estimated_difficulty": difficulty,
        "content_type": "service_page" if is_service else "blog",
        "competing_urls": [r.get("url", "") for r in results_list[:3]],
        "answer_snippet": result.get("answer", "")[:200],
    }


def get_keyword_for_topic(topic: str) -> dict:
    """Create a keyword opportunity dict for a specific topic without API calls.

    Used when the user specifies an exact keyword via CLI.
    """
    service_signals = ["repair", "installation", "replacement", "service", "emergency", "maintenance"]
    is_service = any(s in topic.lower() for s in service_signals)

    return {
        "keyword": topic,
        "intent": "transactional" if is_service else "informational",
        "estimated_difficulty": "medium",
        "content_type": "service_page" if is_service else "blog",
        "competing_urls": [],
        "answer_snippet": "",
    }
