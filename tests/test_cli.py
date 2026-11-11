"""
End-to-end tests for normcorp CLI.
"""

from __future__ import annotations

from pathlib import Path

from normcorp.cli import main


def test_cli_lines_mode(tmp_path: Path) -> None:
    in_file = tmp_path / "input.txt"
    out_file = tmp_path / "output.csv"
    in_file.write_text("Acme Corp\nStandard Chartered Pte Ltd\n", encoding="utf-8")

    exit_code = main(["-i", str(in_file), "-o", str(out_file)])
    assert exit_code == 0

    content = out_file.read_text(encoding="utf-8")
    assert "ACME" in content
    assert "STANDARDCHARTERED" in content


def test_cli_csv_mode(tmp_path: Path) -> None:
    in_file = tmp_path / "input.csv"
    out_file = tmp_path / "output.csv"
    in_file.write_text("id,entity\n1,Google LLC\n", encoding="utf-8")

    exit_code = main(["-i", str(in_file), "-o", str(out_file), "-c", "entity"])
    assert exit_code == 0

    content = out_file.read_text(encoding="utf-8")
    assert "norm_match_key" in content
    assert "GOOGLE" in content


def test_cli_excel_export(tmp_path: Path) -> None:
    in_file = tmp_path / "input.csv"
    out_excel = tmp_path / "output.xlsx"
    in_file.write_text("id,company\n10,Tesla Inc\n", encoding="utf-8")

    exit_code = main(
        ["-i", str(in_file), "-o", str(out_excel), "-c", "company", "--excel"]
    )
    assert exit_code == 0
    assert out_excel.exists()
    assert out_excel.stat().st_size > 0


def test_cli_excel_missing_output() -> None:
    exit_code = main(["--excel"])
    assert exit_code == 1


def test_cli_csv_missing_column(tmp_path: Path) -> None:
    in_file = tmp_path / "input.csv"
    in_file.write_text("id,name\n1,Test\n", encoding="utf-8")

    exit_code = main(["-i", str(in_file), "-c", "nonexistent"])
    assert exit_code == 1
