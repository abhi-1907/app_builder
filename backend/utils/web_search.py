# Helper for online searches
# backend/utils/web_search.py

import requests

def search_web(query: str, max_results: int = 5):
    """
    Performs a simple DuckDuckGo search and returns snippets of text.
    No API key required.
    """
    try:
        url = f"https://duckduckgo.com/html/?q={query}"
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers)
        results = []
        for line in response.text.split("\n"):
            if "<a rel=\"nofollow\" class=\"result__a\"" in line:
                results.append(line)
        return results[:max_results]
    except Exception as e:
        print(f"[WebSearch] Error fetching search results: {e}")
        return []
