"""Unit tests for the pure extractor function (no network needed)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from scraper.extractor import extract_items  # noqa: E402

HTML = """
<div class="list">
  <div class="card"><a class="t" href="/a">Alpha</a><span class="p">$10</span></div>
  <div class="card"><a class="t" href="/b">Beta</a><span class="p">$20</span></div>
  <div class="card"><a class="t" href="/c">Gamma</a></div>
</div>
"""


def test_extracts_text_and_attr():
    rows = extract_items(
        HTML,
        "div.card",
        {"name": ("a.t", None), "url": ("a.t", "href"), "price": ("span.p", None)},
    )
    assert len(rows) == 3
    assert rows[0] == {"name": "Alpha", "url": "/a", "price": "$10"}
    assert rows[1]["name"] == "Beta"
    assert rows[1]["price"] == "$20"


def test_missing_field_is_none():
    rows = extract_items(HTML, "div.card", {"price": ("span.p", None)})
    assert rows[2]["price"] is None


def test_empty_selector_uses_container():
    rows = extract_items("<ul><li>one</li><li>two</li></ul>", "li", {"v": (None, None)})
    assert [r["v"] for r in rows] == ["one", "two"]


if __name__ == "__main__":
    test_extracts_text_and_attr()
    test_missing_field_is_none()
    test_empty_selector_uses_container()
    print("All tests passed.")
