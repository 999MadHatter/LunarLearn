from django import template
import re

register = template.Library()


@register.filter
def youtube_embed(url):
    """Turn a YouTube watch/share URL into an embed URL."""
    if not url:
        return ""
    m = re.search(r"(?:v=|youtu\.be/)([\w-]{11})", url)
    if m:
        return f"https://www.youtube.com/embed/{m.group(1)}"
    if "/embed/" in url:
        return url
    return url
