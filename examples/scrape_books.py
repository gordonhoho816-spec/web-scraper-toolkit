"""Example: scrape books.toscrape.com — a sandbox site explicitly built for
scraping practice (so this demo is safe and legal to run).

Run:
    python examples/scrape_books.py

Outputs books.csv / books.xlsx / books.json next to where you run it.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from scraper import Fetcher, export  # noqa: E402
from scraper.pipeline import page_urls, scrape_pages  # noqa: E402

LIST_TEMPLATE = "https://books.toscrape.com/catalogue/page-{page}.html"

FIELD_RULES = {
    "title": ("h3 a", "title"),
    "price": (".price_color", None),
    "availability": (".availability", None),
    "rating": ("p.star-rating", "class"),
}


def main() -> None:
    urls = page_urls(LIST_TEMPLATE, 1, 3)  # first 3 pages ~= 60 books
    fetcher = Fetcher(delay=0.4, jitter=0.4)
    rows = scrape_pages(
        urls,
        item_selector="article.product_pod",
        field_rules=FIELD_RULES,
        fetcher=fetcher,
        on_page=lambda i, url, n: print(f"  page {i}: {n} items  <- {url}"),
    )

    # The rating's class attribute looks like ['star-rating', 'Three'];
    # keep just the human-readable word.
    for r in rows:
        if isinstance(r["rating"], list):
            r["rating"] = next((c for c in r["rating"] if c != "star-rating"), None)

    print(f"\nScraped {len(rows)} books.")
    df = export(rows, "books.csv")
    export(rows, "books.xlsx")
    export(rows, "books.json")
    print("Saved -> books.csv / books.xlsx / books.json\n")
    print(df.head(8).to_string(index=False))


if __name__ == "__main__":
    main()
