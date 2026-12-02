"""Opt-in topic search for lesson references."""
import os
from urllib.parse import urlsplit

import httpx


def search_topic(topic):
    key = os.environ.get("TAVILY_API_KEY")
    query = topic.strip()
    if not query or len(query) > 160:
        raise ValueError("Enter a public research topic of up to 160 characters.")
    if not key:
        return search_wikipedia(query)
    try:
        response = httpx.post("https://api.tavily.com/search",
                              headers={"Authorization": f"Bearer {key}"},
                              json={"query": query, "max_results": 5, "include_answer": False},
                              timeout=18)
        response.raise_for_status()
        hits = response.json()["results"]
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        raise RuntimeError("Web search failed. Check the Tavily configuration and try again.") from exc
    references = {}
    for hit in hits:
        url = hit.get("url", "")
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            continue
        references[url] = {"title": str(hit.get("title") or parsed.hostname)[:160],
                           "url": url, "note": str(hit.get("content", ""))[:500]}
    if not references:
        raise RuntimeError("Web search returned no usable references.")
    return list(references.values())


def search_wikipedia(query):
    """Look up related reading through the public MediaWiki search API."""
    try:
        response = httpx.get(
            "https://en.wikipedia.org/w/api.php",
            params={"action": "query", "list": "search", "srsearch": query,
                    "srnamespace": 0, "srlimit": 4, "srprop": "", "format": "json"},
            headers={"User-Agent": "aivideo-Studio/1.0 (local educational lesson research)"},
            timeout=12,
        )
        response.raise_for_status()
        hits = response.json()["query"]["search"]
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        raise RuntimeError("Wikipedia search is unavailable. You can retry or leave research blank.") from exc
    if not hits:
        raise RuntimeError("Wikipedia found no pages for this research topic.")
    return [{"title": str(hit["title"])[:160],
             "url": f"https://en.wikipedia.org/?curid={int(hit['pageid'])}",
             "note": "Wikipedia background reading.", "provider": "wikipedia"} for hit in hits]
