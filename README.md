# web-scraper-toolkit

![Python](https://img.shields.io/badge/python-3.8%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green)

A small, **polite**, config-driven web-scraping toolkit in Python. Point it at a
site, describe the fields you want with CSS selectors, and get clean
**CSV / Excel / JSON** out — with correct encoding (no more `Â£` or garbled
中文), automatic retries, and built-in rate limiting.

> **中文说明**：一个轻量、**有礼貌**(自动限速/重试/轮换 UA)的 Python 爬虫工具包。
> 给定网址 + 想要的字段(用 CSS 选择器描述),即可导出干净的 **CSV / Excel / JSON**,
> 并**正确处理编码**(中文不乱码,这是很多爬虫翻车的地方)。可按需定制到任意网站。

---

## Features / 特性

- 🧱 **Config-driven extraction** — describe records as `{field: (css_selector, attr)}`; no boilerplate per site.
- 🤝 **Polite by default** — per-request delay + jitter, so you don't hammer servers.
- 🔁 **Automatic retries** — exponential backoff on `429/500/502/503/504`, respects `Retry-After`.
- 🎭 **User-agent rotation** — a pool of realistic UAs, rotated per request.
- 🈶 **Correct encoding** — sniffs the real charset when the server lies; CSV is written UTF-8-BOM so Excel shows 中文 correctly.
- 📤 **One-line export** — `.csv`, `.xlsx`, `.json` chosen automatically by file extension.
- 🧪 **Testable core** — the extractor is a pure `HTML -> list[dict]` function with unit tests.

## Install

```bash
pip install -r requirements.txt
```

## Quick start

```python
from scraper import Fetcher, extract_items, export

html = Fetcher(delay=1.0).get("https://example.com/products?page=1")

rows = extract_items(
    html,
    item_selector="div.product",          # each record's container
    field_rules={
        "name":  ("h2.title", None),       # None  -> element text
        "price": ("span.price", None),
        "link":  ("a", "href"),            # "href" -> read that attribute
    },
)

export(rows, "products.xlsx")              # or .csv / .json
```

## Run the example

A runnable demo that scrapes [books.toscrape.com](https://books.toscrape.com)
(a sandbox site **made for** scraping practice, so it's safe and legal to run):

```bash
python examples/scrape_books.py
```

Real output (first rows of 60 scraped books):

```
                                 title   price availability rating
                  A Light in the Attic £51.77     In stock  Three
                    Tipping the Velvet £53.74     In stock    One
                           Soumission  £50.10     In stock    One
                         Sharp Objects £47.82     In stock   Four
 Sapiens: A Brief History of Humankind £54.23     In stock   Five
```

…and writes `books.csv`, `books.xlsx`, `books.json`.

## Adapt it to your own site / 改成你的目标网站

Two things to change: the **list URL(s)** and the **field rules**.

```python
from scraper import Fetcher, export
from scraper.pipeline import page_urls, scrape_pages

urls = page_urls("https://yoursite.com/list?p={page}", start=1, end=10)

rows = scrape_pages(
    urls,
    item_selector="li.card",
    field_rules={
        "title": ("h3", None),
        "price": (".price", None),
        "url":   ("a.detail", "href"),
    },
    fetcher=Fetcher(delay=1.5),   # be gentle on slower sites
)
export(rows, "result.xlsx")
```

## Project structure

```
scraper/
  fetcher.py     # polite HTTP: UA rotation, retries/backoff, rate limit, encoding
  extractor.py   # pure HTML -> list[dict] via CSS selectors (unit-tested)
  exporter.py    # DataFrame -> csv / xlsx / json
  pipeline.py    # fetch + paginate + extract helpers
examples/
  scrape_books.py
tests/
  test_extractor.py
```

## Tests

```bash
python tests/test_extractor.py      # or: pytest
```

## Responsible scraping / 合规提示

This tool is for collecting **publicly available** data you are allowed to
access. Please respect each site's `robots.txt` and Terms of Service, keep
request rates gentle (that's why delays are on by default), and don't collect
personal or copyrighted data you don't have the right to use.

> 请只用于抓取**你有权访问的公开数据**,遵守目标站的 `robots.txt` 与服务条款,
> 控制请求频率,不要采集无权使用的个人信息或受版权保护的内容。

## License

MIT — see [LICENSE](LICENSE).
