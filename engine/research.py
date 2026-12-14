"""Research stage: turn today's sport into a brief a human can approve.

Collection primitives live in pipeline/run.py (free RSS, no keys). This module
wraps them into a brief with stable source ids so every claim in a script can
be traced back to a headline.
"""

import json
import pathlib

from pipeline import run as collector

from . import config


def collect(max_stories=None):
    stories = collector.collect()
    limit = max_stories or config.settings()["research"]["max_stories"]
    trends = collector.fetch_trends()
    ranked = collector.rank(stories, trends)[:limit]
    for index, story in enumerate(ranked, 1):
        story["source_id"] = f"s{index}"
    return ranked


def brief(stories, topic=None, question=None):
    """A research brief. Facts are headline-level only: nothing is inferred."""
    lead = topic or (stories[0]["title"] if stories else "No stories collected")
    if question is None:
        question = f"Is {lead.rstrip('.').lower()} actually a problem?"
    return {
        "topic": lead,
        "central_question": question,
        "generated_from": "free RSS feeds",
        "story_count": len(stories),
        "facts": [
            {
                "source_id": story["source_id"],
                "headline": story["title"],
                "source": story["source"],
                "sport": story["sport"],
                "published": story.get("published", ""),
                "url": story["url"],
                "summary": story.get("summary", ""),
                "verified": False,
            }
            for story in stories
        ],
        "uncertainties": [
            "Headlines only: no fee, score, quote or injury detail is confirmed.",
            "Anything not in the facts list must not be stated as fact.",
        ],
    }


def save(brief_doc, episode_dir):
    path = pathlib.Path(episode_dir) / "research" / "brief.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(brief_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def as_prompt_text(brief_doc):
    lines = [f"TOPIC: {brief_doc['topic']}", f"CENTRAL QUESTION: {brief_doc['central_question']}", ""]
    for fact in brief_doc["facts"]:
        lines.append(f"[{fact['source_id']}] ({fact['sport']}, {fact['source']}) {fact['headline']}")
        if fact["summary"]:
            lines.append(f"    {fact['summary']}")
    lines.append("")
    lines.append("RULES: use only these headlines. Do not invent scores, fees, quotes or injuries.")
    return "\n".join(lines)
