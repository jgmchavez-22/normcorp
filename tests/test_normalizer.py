"""
Unit tests for EntityNormalizer.
"""

from __future__ import annotations

import pytest

from normcorp.normalizer import EntityNormalizer, NormalizedEntity


@pytest.mark.parametrize(
    "raw,expected_clean,expected_key,expected_suffix",
    [
        (
            "Standard Chartered Pte. Ltd.",
            "Standard Chartered",
            "STANDARDCHARTERED",
            "LTD",
        ),
        (
            "Google, LLC",
            "Google",
            "GOOGLE",
            "LLC",
        ),
        (
            "Tesla, Inc.",
            "Tesla",
            "TESLA",
            "INC",
        ),
        (
            "Microsoft Corporation",
            "Microsoft",
            "MICROSOFT",
            "CORP",
        ),
        (
            "Barclays PLC",
            "Barclays",
            "BARCLAYS",
            "PLC",
        ),
        (
            "Siemens AG",
            "Siemens",
            "SIEMENS",
            "AG",
        ),
        (
            "SAP SE & Co. KG",
            "SAP SE & Co",
            "SAPSECO",
            "KG",
        ),
        (
            "Heineken B.V.",
            "Heineken",
            "HEINEKEN",
            "BV",
        ),
        (
            "TotalEnergies S.A.",
            "TotalEnergies",
            "TOTALENERGIES",
            "SA",
        ),
        (
            "Eni S.p.A.",
            "Eni",
            "ENI",
            "SPA",
        ),
        (
            "San Miguel Corp.",
            "San Miguel",
            "SANMIGUEL",
            "CORP",
        ),
        (
            "Duran & Duran-Schulze Law OPC",
            "Duran & Duran-Schulze Law",
            "DURANDURANSCHULZELAW",
            "OPC",
        ),
        (
            "Petronas Gas Berhad",
            "Petronas Gas",
            "PETRONASGAS",
            "BHD",
        ),
    ],
)
def test_normalizer_jurisdiction_patterns(
    raw: str,
    expected_clean: str,
    expected_key: str,
    expected_suffix: str,
) -> None:
    res = EntityNormalizer.normalize(raw)
    assert res.cleaned_name == expected_clean
    assert res.match_key == expected_key
    assert res.detected_suffix == expected_suffix


@pytest.mark.parametrize(
    "token,expected_soundex",
    [
        ("ACME", "A250"),
        ("GOOGLE", "G240"),
        ("MICROSOFT", "M262"),
        ("STANDARDCHARTERED", "S353"),
        ("BARCLAYS", "B624"),
        ("", ""),
        ("12345", ""),
        ("A", "A000"),
    ],
)
def test_soundex_computation(token: str, expected_soundex: str) -> None:
    assert EntityNormalizer._compute_soundex(token) == expected_soundex


def test_normalizer_edge_cases() -> None:
    # None handling
    none_res = EntityNormalizer.normalize(None)
    assert none_res.raw_name == ""
    assert none_res.match_key == ""
    assert none_res.soundex_key == ""

    # Empty string
    empty_res = EntityNormalizer.normalize("   ")
    assert empty_res.raw_name == ""
    assert empty_res.match_key == ""

    # Non-string object
    int_res = EntityNormalizer.normalize(12345)  # type: ignore[arg-type]
    assert int_res.match_key == ""


def test_prefix_slices() -> None:
    res = EntityNormalizer.normalize("International Business Machines Corporation")
    assert res.match_key == "INTERNATIONALBUSINESSMACHINES"
    assert res.prefix_25 == "INTERNATIONALBUSINESSMACH"
    assert res.prefix_15 == "INTERNATIONALBU"
    assert res.prefix_10 == "INTERNATIO"


def test_batch_normalize() -> None:
    names = ["Google LLC", "Tesla Inc", None, "Apple Corp"]
    results = list(EntityNormalizer.batch_normalize(names))
    assert len(results) == 4
    assert isinstance(results[0], NormalizedEntity)
    assert results[0].match_key == "GOOGLE"
    assert results[1].match_key == "TESLA"
    assert results[2].match_key == ""
    assert results[3].match_key == "APPLE"
