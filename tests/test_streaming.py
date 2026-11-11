"""
Unit tests for streaming I/O operations.
"""

from __future__ import annotations

import io

import pytest

from normcorp.streaming import stream_csv, stream_lines


def test_stream_csv_success() -> None:
    csv_data = (
        "id,company_name,country\n"
        "1,Standard Chartered Pte Ltd,Singapore\n"
        "2,Google LLC,USA\n"
    )
    in_buf = io.StringIO(csv_data)
    out_buf = io.StringIO()

    count = stream_csv(in_buf, out_buf, "company_name")
    assert count == 2

    out_buf.seek(0)
    lines = out_buf.getvalue().strip().split("\n")
    assert len(lines) == 3  # Header + 2 rows
    assert "norm_match_key" in lines[0]
    assert "STANDARDCHARTERED" in lines[1]
    assert "GOOGLE" in lines[2]


def test_stream_csv_missing_column() -> None:
    csv_data = "id,name\n1,Acme\n"
    in_buf = io.StringIO(csv_data)
    out_buf = io.StringIO()

    with pytest.raises(ValueError, match="Target column 'missing_col' not found"):
        stream_csv(in_buf, out_buf, "missing_col")


def test_stream_lines_success() -> None:
    text_data = "Acme Corp\nGlobex LLC\nInitech\n"
    in_buf = io.StringIO(text_data)
    out_buf = io.StringIO()

    count = stream_lines(in_buf, out_buf)
    assert count == 3

    out_buf.seek(0)
    lines = out_buf.getvalue().strip().split("\n")
    assert len(lines) == 4
    assert lines[0].startswith("raw_name,norm_cleaned_name")
    assert "ACME" in lines[1]
    assert "GLOBEX" in lines[2]
