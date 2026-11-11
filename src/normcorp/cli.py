"""
Command-line interface for normcorp streaming execution.
"""

from __future__ import annotations

import argparse
import sys
from typing import TextIO

from normcorp import __version__
from normcorp.excel import export_excel_with_formulas
from normcorp.streaming import stream_csv, stream_lines


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="normcorp",
        description=(
            "Streamingly normalize legal entities and generate "
            "deterministic match keys."
        ),
    )
    parser.add_argument(
        "-i",
        "--input",
        type=str,
        default="-",
        help="Input file path (defaults to standard input '-')",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default="-",
        help="Output file path (defaults to standard output '-')",
    )
    parser.add_argument(
        "-c",
        "--column",
        type=str,
        default=None,
        help=(
            "Column name containing entity names in CSV. "
            "If omitted, input is processed as raw lines."
        ),
    )
    parser.add_argument(
        "-d",
        "--delimiter",
        type=str,
        default=",",
        help="CSV delimiter (default: ',')",
    )
    parser.add_argument(
        "--excel",
        action="store_true",
        help=(
            "Export as formatted Excel workbook with formula helpers "
            "(requires -o <path.xlsx>)"
        ),
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(args: list[str] | None = None) -> int:
    parser = build_parser()
    parsed = parser.parse_args(args)

    if parsed.excel:
        if parsed.output == "-":
            sys.stderr.write(
                "Error: --excel export requires an explicit output path "
                "(e.g. -o output.xlsx)\n"
            )
            return 1
        if not parsed.column:
            sys.stderr.write(
                "Error: --excel export requires a target column name via -c/--column\n"
            )
            return 1

        in_stream: TextIO = (
            sys.stdin if parsed.input == "-" else open(parsed.input, encoding="utf-8")
        )
        try:
            count = export_excel_with_formulas(in_stream, parsed.output, parsed.column)
            sys.stderr.write(
                f"Successfully processed {count} records into Excel: {parsed.output}\n"
            )
            return 0
        except Exception as err:
            sys.stderr.write(f"Error exporting Excel: {err}\n")
            return 1
        finally:
            if in_stream is not sys.stdin:
                in_stream.close()

    # Standard stream processing
    in_stream = (
        sys.stdin if parsed.input == "-" else open(parsed.input, encoding="utf-8")
    )
    out_stream: TextIO = (
        sys.stdout
        if parsed.output == "-"
        else open(parsed.output, "w", encoding="utf-8", newline="")
    )

    try:
        if parsed.column:
            stream_csv(in_stream, out_stream, parsed.column, delimiter=parsed.delimiter)
        else:
            stream_lines(in_stream, out_stream)
        return 0
    except Exception as err:
        sys.stderr.write(f"Error: {err}\n")
        return 1
    finally:
        if in_stream is not sys.stdin:
            in_stream.close()
        if out_stream is not sys.stdout:
            out_stream.close()


if __name__ == "__main__":
    sys.exit(main())
