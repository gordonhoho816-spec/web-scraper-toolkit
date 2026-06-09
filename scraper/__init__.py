"""web-scraper-toolkit — a small, polite, config-driven web scraping toolkit.

Quick start:
    from scraper import Fetcher, extract_items, export
    html = Fetcher().get("https://example.com")
    rows = extract_items(html, "div.item", {"title": ("h2", None)})
    export(rows, "out.xlsx")
"""
from .fetcher import Fetcher
from .extractor import extract_items
from .exporter import export

__all__ = ["Fetcher", "extract_items", "export"]
__version__ = "0.1.0"
