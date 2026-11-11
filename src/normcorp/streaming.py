"""
Streaming I/O pipeline for processing large tabular datasets in constant O(1) memory.
"""

from __future__ import annotations

import csv
from typing import TextIO

from normcorp.normalizer import EntityNormalizer

NORM_FIELDS = [
    "norm_cleaned_name",
    "norm_match_key",
    "norm_detected_suffix",
    "norm_prefix_25",
    "norm_prefix_15",
    "norm_prefix_10",
    "norm_soundex",
]


def stream_csv(
    input_file: TextIO,
    output_file: TextIO,
    column_name: str,
    delimiter: str = ",",
) -> int:
    """
    Stream a CSV file from input to output, appending normalized columns.

    Args:
        input_file: Open readable text stream.
        output_file: Open writable text stream.
        column_name: Name of header column containing entity strings.
        delimiter: CSV delimiter character (default: ',').

    Returns:
        Total number of data rows processed.
    """
    reader = csv.DictReader(input_file, delimiter=delimiter)
    if not reader.fieldnames or column_name not in reader.fieldnames:
        cols = reader.fieldnames
        raise ValueError(
            f"Target column '{column_name}' not found. Available columns: {cols}"
        )

    out_fields = list(reader.fieldnames) + NORM_FIELDS
    writer = csv.DictWriter(output_file, fieldnames=out_fields, delimiter=delimiter)
    writer.writeheader()

    count = 0
    for row in reader:
        raw_val = row.get(column_name, "")
        norm = EntityNormalizer.normalize(raw_val)
        row["norm_cleaned_name"] = norm.cleaned_name
        row["norm_match_key"] = norm.match_key
        row["norm_detected_suffix"] = norm.detected_suffix or ""
        row["norm_prefix_25"] = norm.prefix_25
        row["norm_prefix_15"] = norm.prefix_15
        row["norm_prefix_10"] = norm.prefix_10
        row["norm_soundex"] = norm.soundex_key
        writer.writerow(row)
        count += 1

    return count


def stream_lines(input_file: TextIO, output_file: TextIO) -> int:
    """
    Stream plain text line-by-line, writing CSV header and normalized columns.
    """
    writer = csv.writer(output_file)
    writer.writerow(["raw_name"] + NORM_FIELDS)

    count = 0
    for line in input_file:
        cleaned_line = line.strip()
        if not cleaned_line:
            continue
        norm = EntityNormalizer.normalize(cleaned_line)
        writer.writerow(
            [
                norm.raw_name,
                norm.cleaned_name,
                norm.match_key,
                norm.detected_suffix or "",
                norm.prefix_25,
                norm.prefix_15,
                norm.prefix_10,
                norm.soundex_key,
            ]
        )
        count += 1

    return count
