"""Export scraped records to CSV / Excel / JSON via pandas.

CSV is written as UTF-8 with BOM ("utf-8-sig") so Chinese text opens correctly
in Microsoft Excel without garbled characters."""
from __future__ import annotations

import pandas as pd


def export(rows: list[dict], path: str) -> pd.DataFrame:
    """Write ``rows`` to ``path``; format is chosen by file extension.

    Supported: .csv, .xlsx/.xls, .json. Returns the DataFrame for convenience.
    """
    df = pd.DataFrame(rows)
    lower = path.lower()
    if lower.endswith(".csv"):
        df.to_csv(path, index=False, encoding="utf-8-sig")
    elif lower.endswith((".xlsx", ".xls")):
        df.to_excel(path, index=False)
    elif lower.endswith(".json"):
        df.to_json(path, orient="records", force_ascii=False, indent=2)
    else:
        raise ValueError(f"Unsupported output extension: {path!r}")
    return df
