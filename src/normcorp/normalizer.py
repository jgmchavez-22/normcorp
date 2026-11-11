"""
Core deterministic legal entity normalization and blocking key engine.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from typing import ClassVar

from normcorp.constants import JURISDICTION_PATTERNS


@dataclass(frozen=True)
class NormalizedEntity:
    """Immutable representation of a normalized legal entity."""

    raw_name: str
    cleaned_name: str
    match_key: str
    detected_suffix: str | None
    prefix_25: str
    prefix_15: str
    prefix_10: str
    soundex_key: str


class EntityNormalizer:
    """
    High-throughput, deterministic legal entity standardizer.
    Strips recognized jurisdictional suffixes, removes punctuation noise,
    and calculates multi-tiered blocking keys (prefixes and phonetic codes).
    """

    NOISE_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"[^A-Za-z0-9]")
    WHITESPACE_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"\s+")
    LEADING_TRAILING_PUNCT: ClassVar[re.Pattern[str]] = re.compile(
        r"^[\s,.\-&/]+|[\s,.\-&/]+$"
    )

    @classmethod
    def normalize(cls, name: str | None) -> NormalizedEntity:
        """
        Normalize a company name and extract standard match keys.

        Args:
            name: Raw company or entity string (can be None or empty).

        Returns:
            NormalizedEntity dataclass containing cleaned variants and keys.
        """
        if not name or not isinstance(name, str):
            return NormalizedEntity(
                raw_name="" if name is None else str(name),
                cleaned_name="",
                match_key="",
                detected_suffix=None,
                prefix_25="",
                prefix_15="",
                prefix_10="",
                soundex_key="",
            )

        raw = name.strip()
        working = raw
        detected_suffix: str | None = None

        # 1. Match and strip legal suffix
        for pattern, std_suffix in JURISDICTION_PATTERNS:
            match = pattern.search(working)
            if match:
                detected_suffix = std_suffix
                working = pattern.sub("", working)
                break

        # 2. Normalize whitespace and trim orphan punctuation
        working = cls.WHITESPACE_PATTERN.sub(" ", working).strip()
        cleaned_display = cls.LEADING_TRAILING_PUNCT.sub("", working).strip()

        # 3. Create stripped uppercase deterministic match key
        match_key = cls.NOISE_PATTERN.sub("", working).upper()

        # 4. Generate American Soundex phonetic blocking code
        soundex = cls._compute_soundex(match_key)

        return NormalizedEntity(
            raw_name=raw,
            cleaned_name=cleaned_display,
            match_key=match_key,
            detected_suffix=detected_suffix,
            prefix_25=match_key[:25],
            prefix_15=match_key[:15],
            prefix_10=match_key[:10],
            soundex_key=soundex,
        )

    @classmethod
    def batch_normalize(cls, names: Iterable[str | None]) -> Iterator[NormalizedEntity]:
        """Streamingly normalize an iterable of entity names."""
        for name in names:
            yield cls.normalize(name)

    @staticmethod
    def _compute_soundex(token: str) -> str:
        """
        Compute standard 4-character American Soundex code for blocking partitions.
        Non-alpha characters are skipped; returns empty string if no letters exist.
        """
        if not token:
            return ""

        # Filter strictly alpha characters for phonetic soundex
        letters = [c.upper() for c in token if c.isalpha()]
        if not letters:
            return ""

        first_letter = letters[0]

        mapping = {
            "B": "1",
            "F": "1",
            "P": "1",
            "V": "1",
            "C": "2",
            "G": "2",
            "J": "2",
            "K": "2",
            "Q": "2",
            "S": "2",
            "X": "2",
            "Z": "2",
            "D": "3",
            "T": "3",
            "L": "4",
            "M": "5",
            "N": "5",
            "R": "6",
        }

        encoded: list[str] = [first_letter]
        prev_code = mapping.get(first_letter, "0")

        for char in letters[1:]:
            code = mapping.get(char, "0")
            if code != "0":
                if code != prev_code:
                    encoded.append(code)
                prev_code = code
            else:
                prev_code = "0"

            if len(encoded) == 4:
                break

        while len(encoded) < 4:
            encoded.append("0")

        return "".join(encoded)
