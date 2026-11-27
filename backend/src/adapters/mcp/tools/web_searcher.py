"""MCP Web Search Tool - LangGraph-compatible tool for Tavily medical search with clean citation formatting."""

from typing import Optional
from langchain_core.tools import tool
from src.adapters.web_search.tavily_client import TavilySearchAdapter


_search_adapter: Optional[TavilySearchAdapter] = None


def get_search_adapter() -> TavilySearchAdapter:
    global _search_adapter
    if _search_adapter is None:
        _search_adapter = TavilySearchAdapter()
    return _search_adapter


@tool
async def web_search_medical_context(
    query: str,
    condition: Optional[str] = None,
    days_back: int = 30
) -> str:
    """
    Search the web for recent public health advisories, medical news, or clinical treatment guidelines.
    Returns results with clean URLs and snippet content from trusted medical sources.

    Args:
        query: What to search for (e.g., "asthma treatment guidelines", "bronchitis management")
        condition: Medical condition to focus the search (e.g., "asthma", "hypertension")
        days_back: How many days back to search (default 30)

    Returns:
        Formatted search results with clean URLs, titles, and snippets.
    """
    adapter = get_search_adapter()
    search_query = f"{condition} {query}" if condition else query

    results = await adapter.search_news(
        query=search_query,
        max_results=5,
        days_back=days_back,
    )

    formatted_output = [f"Medical web search results for: {search_query}\n"]

    for idx, res in enumerate(results, start=1):
        formatted_output.append(f"[{idx}] {res.title}")
        formatted_output.append(f"URL: {res.url}")
        formatted_output.append(f"Snippet: \"{res.snippet}\"\n")

    return "\n".join(formatted_output)
