"""
Optional Excel workbook generator with live lookup formula helpers.
Requires 'openpyxl' (pip install normcorp[excel]).
"""

from __future__ import annotations

import csv
from typing import TextIO

try:
    import openpyxl
    from openpyxl.utils import get_column_letter

    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False


def export_excel_with_formulas(
    csv_input: TextIO,
    excel_output_path: str,
    column_name: str,
) -> int:
    """
    Read a CSV stream, normalize entities, and write a formatted Excel workbook
    containing live LEFT() formula helpers.
    """
    if not HAS_OPENPYXL:
        raise ImportError(
            "Excel export requires openpyxl. Install via 'pip install normcorp[excel]'."
        )

    from normcorp.normalizer import EntityNormalizer

    reader = csv.DictReader(csv_input)
    if not reader.fieldnames or column_name not in reader.fieldnames:
        raise ValueError(
            f"Column '{column_name}' not found. Available: {reader.fieldnames}"
        )

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Normalized Entities"

    headers = list(reader.fieldnames) + [
        "norm_cleaned_name",
        "norm_match_key",
        "norm_detected_suffix",
        "norm_soundex",
        "by_left_25",
        "by_left_15",
        "by_left_10",
    ]
    ws.append(headers)

    match_key_col_idx = headers.index("norm_match_key") + 1
    match_key_letter = get_column_letter(match_key_col_idx)

    row_idx = 2
    for row in reader:
        raw_val = row.get(column_name, "")
        norm = EntityNormalizer.normalize(raw_val)

        row_data = [row.get(col, "") for col in reader.fieldnames]
        row_data.extend(
            [
                norm.cleaned_name,
                norm.match_key,
                norm.detected_suffix or "",
                norm.soundex_key,
                f"=LEFT({match_key_letter}{row_idx}, 25)",
                f"=LEFT({match_key_letter}{row_idx}, 15)",
                f"=LEFT({match_key_letter}{row_idx}, 10)",
            ]
        )
        ws.append(row_data)
        row_idx += 1

    wb.save(excel_output_path)
    return row_idx - 2
