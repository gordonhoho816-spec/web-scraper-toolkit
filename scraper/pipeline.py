"""Glue helpers that tie fetch -> extract together over multiple pages."""
from __future__ import annotations

from collections.abc import Callable, Iterable

from .extractor import Rule, extract_items
from .fetcher import Fetcher


def page_urls(template: str, start: int = 1, end: int = 1) -> list[str]:
    """Build a list of page URLs from a template containing ``{page}``.

    >>> page_urls("https://site.com/list?p={page}", 1, 3)
    ['https://site.com/list?p=1', 'https://site.com/list?p=2', 'https://site.com/list?p=3']
    """
    return [template.format(page=p) for p in range(start, end + 1)]


def scrape_pages(
    urls: Iterable[str],
    item_selector: str,
    field_rules: dict[str, Rule],
    fetcher: Fetcher | None = None,
    on_page: Callable[[int, str, int], None] | None = None,
) -> list[dict]:
    """Fetch each URL, extract records, and concatenate them.

    ``on_page(index, url, n_items)`` is called after each page for progress.
    """
    fetcher = fetcher or Fetcher()
    rows: list[dict] = []
    for index, url in enumerate(urls, 1):
        html = fetcher.get(url)
        items = extract_items(html, item_selector, field_rules)
        rows.extend(items)
        if on_page:
            on_page(index, url, len(items))
    return rows
