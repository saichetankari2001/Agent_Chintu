import os
from tavily import TavilyClient

_client = None


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        api_key = os.environ.get("TAVILY_API_KEY")
        if not api_key:
            raise RuntimeError("TAVILY_API_KEY is not set in .env")
        _client = TavilyClient(api_key=api_key)
    return _client


def search(query: str) -> str:
    """Searches the web and returns a short summary of the top results.

    Args:
        query: The search query text.
    """
    try:
        client = _get_client()
        response = client.search(query=query, max_results=3)
        results = response.get("results", [])
        if not results:
            return f"No results found for: {query}"
        lines = [
            f"- {r['title']}: {r['content'][:200]} (source: {r['url']})"
            for r in results
        ]
        return "\n".join(lines)
    except Exception as e:
        return f"Error performing web search: {e}"
