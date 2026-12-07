"""
Auto-suggest educational YouTube videos for a lesson.

Priority:
1. If YOUTUBE_API_KEY is set, use YouTube Data API search (embeddable, educational bias).
2. Else build a strong search query (Khan Academy / Crash Course bias) and a watch-search URL
   teachers can open; optionally set a known-good embed if we match a simple topic map.
"""
from __future__ import annotations

import os
import re
import urllib.parse
import urllib.request
import json
from typing import Optional, Tuple


def build_search_query(course_title: str, lesson_title: str) -> str:
    parts = []
    if course_title:
        parts.append(course_title)
    if lesson_title:
        parts.append(lesson_title)
    parts.append("explained")
    # Prefer classroom-friendly sources in the query text
    parts.append("Khan Academy OR Crash Course OR educational")
    q = " ".join(parts)
    q = re.sub(r"\s+", " ", q).strip()
    return q[:200]


def youtube_search_url(query: str) -> str:
    return "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)


def youtube_embed(video_id: str) -> str:
    return f"https://www.youtube.com/embed/{video_id}"


def youtube_watch(video_id: str) -> str:
    return f"https://www.youtube.com/watch?v={video_id}"


# Lightweight fallback map for common HS topics (no API required)
TOPIC_FALLBACKS = {
    "linear equations": "rYQ5xqo_KEE",  # often used educational; teachers can replace
    "photosynthesis": "uixA8ZXx0YI",
    "cell structure": "URUJD5NEXC8",
    "pythagorean": "AA6RfgP-AHU",
    "supply and demand": "g9aDizJpdIk",
    "constitution": "HsZD5Lpqz2U",
    "python variables": "cQT33yu9pY8",
    "html css": "UB1O30fR-EE",
}


def fallback_video_id(lesson_title: str) -> Optional[str]:
    t = (lesson_title or "").lower()
    for key, vid in TOPIC_FALLBACKS.items():
        if key in t:
            return vid
    return None


def suggest_via_api(query: str) -> Optional[str]:
    key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not key:
        return None
    params = urllib.parse.urlencode({
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": 5,
        "safeSearch": "strict",
        "videoEmbeddable": "true",
        "relevanceLanguage": "en",
        "key": key,
    })
    url = f"https://www.googleapis.com/youtube/v3/search?{params}"
    try:
        with urllib.request.urlopen(url, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        items = data.get("items") or []
        for item in items:
            vid = (item.get("id") or {}).get("videoId")
            if vid:
                return vid
    except Exception as e:
        print(f"[subject] youtube api suggest failed: {e}")
    return None


def suggest_video(course_title: str, lesson_title: str) -> Tuple[str, str, str]:
    """
    Returns (video_url, search_query, source).
    video_url may be embed or watch URL; search_query always set for teacher override.
    """
    query = build_search_query(course_title, lesson_title)
    vid = suggest_via_api(query)
    source = "youtube_api"
    if not vid:
        vid = fallback_video_id(lesson_title)
        source = "topic_fallback" if vid else "search_only"
    if vid:
        return youtube_watch(vid), query, source
    return youtube_search_url(query), query, source


def apply_suggestion_to_lesson(lesson) -> str:
    """Write suggested video onto lesson; return status message."""
    course_title = lesson.course.title if lesson.course_id else ""
    url, query, source = suggest_video(course_title, lesson.title)
    lesson.video_search_query = query
    # Only auto-fill embeddable watch links; search URLs stay in search_query
    if "watch?v=" in url or "youtu.be/" in url or "/embed/" in url:
        lesson.video_url = url
    lesson.save(update_fields=["video_url", "video_search_query"] if lesson.video_url else ["video_search_query"])
    if source == "search_only":
        return f"Search ready (no auto pick). Open: {url}"
    return f"Video set via {source}."
