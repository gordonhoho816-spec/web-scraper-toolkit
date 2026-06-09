"""Turn raw HTML into a list of dict records using simple CSS-selector rules.

This is intentionally a pure function (HTML in, list[dict] out) so it is trivial
to unit-test without any network access."""
from __future__ import annotations

from bs4 import BeautifulSoup

# A "rule" is (css_selector, attr).
#   - css_selector: selector relative to each item container; "" or None = the
#     container itself.
#   - attr: an attribute name to read (e.g. "href"), or None to read text.
Rule = tuple[str | None, str | None]


def extract_items(
    html: str,
    item_selector: str,
    field_rules: dict[str, Rule],
    parser: str = "html.parser",
) -> list[dict]:
    """Extract a list of records from ``html``.

    Parameters
    ----------
    html : str
        Raw HTML markup.
    item_selector : str
        CSS selector matching each record's container element.
    field_rules : dict[str, Rule]
        Maps an output field name to a (css_selector, attr) rule.
    parser : str
        BeautifulSoup parser. "html.parser" needs no extra deps; "lxml" is
        faster if installed.

    Returns
    -------
    list[dict]
        One dict per matched container. Missing fields are ``None``.
    """
    soup = BeautifulSoup(html, parser)
    records: list[dict] = []
    for node in soup.select(item_selector):
        row: dict = {}
        for field, (selector, attr) in field_rules.items():
            element = node.select_one(selector) if selector else node
            if element is None:
                row[field] = None
            elif attr:
                # Note: class attributes come back as a list of tokens.
                row[field] = element.get(attr)
            else:
                row[field] = element.get_text(strip=True)
        records.append(row)
    return records
