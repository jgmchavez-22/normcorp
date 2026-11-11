# normcorp

[![CI](https://github.com/jgmchavez-22/normcorp/actions/workflows/ci.yml/badge.svg)](https://github.com/jgmchavez-22/normcorp/actions)
[![PyPI version](https://img.shields.io/pypi/v/normcorp.svg)](https://pypi.org/project/normcorp/)
[![Python](https://img.shields.io/badge/Python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

> High-throughput, deterministic legal entity normalization and phonetic blocking key engine for data pipelines, CRM migrations, and Excel workflows.

---

## The Problem: The Fuzzy Matching Trap

When reconciling millions of company records across CRM databases (Salesforce, HubSpot), ERPs (SAP, NetSuite), and corporate registries (SEC, Companies House, ACRA), naive fuzzy string matching (Levenshtein, Jaro-Winkler) suffers from two fatal flaws:

1. **Quadratic Complexity ($O(N^2)$):** Comparing 100,000 unindexed records requires 10 billion distance calculations, causing pipeline timeouts or heavy compute bills.
2. **The "Two-Way Failure Trap":** Loosening fuzzy thresholds to catch variations (*"Acme Pte Ltd"* vs *"Acme Limited"*) triggers catastrophic false-positive merges between distinct companies.

### The Solution: Deterministic-First Blocking

Data engineering consensus is unambiguous: **always exhaust strict, deterministic standardization and partition by blocking keys before introducing probabilistic models.**

`normcorp` provides a zero-dependency, $O(1)$-memory streaming engine that standardizes corporate structures across global jurisdictions, extracts stripped alphanumeric match keys, computes phonetic Soundex codes for index blocking, and injects native Excel lookup formulas.

---

## Architecture

```
[Raw Entity Stream / File]
          |
          v
+-------------------------------------------------------+
| 1. Jurisdictional Lexer & Suffix Normalizer           |
|    - Strips: Pte Ltd, GmbH, LLC, Inc, Corp, SA, BHD   |
|    - Trims orphan punctuation & whitespace            |
+-------------------------------------------------------+
          |
          +---------------------------------------------+
          |                                             |
          v                                             v
+-------------------------------+             +--------------------+
| 2. Deterministic Match Keys   |             | 3. Soundex Code    |
|    - Canonical Clean Name     |             |    - 4-char phonetic|
|    - Alphanumeric Join Key    |             |      blocking key  |
|    - Left 25/15/10 Prefixes   |             +--------------------+
+-------------------------------+                       |
          |                                             |
          +----------------------+----------------------+
                                 |
                                 v
          +---------------------------------------------+
          | 4. Output Generator                         |
          |    - Constant O(1) CSV Stream               |
          |    - Native Excel Workbook with LEFT()      |
          |      lookup formula injection               |
          +---------------------------------------------+
```

---

## Installation

```bash
# Core library and CLI (zero external dependencies)
pip install normcorp

# With Excel export support
pip install normcorp[excel]
```

---

## Quickstart

### 1. Command-Line Interface (CLI)

Stream CSV files or standard input through the CLI:

```bash
# Stream CSV and append normalized columns
normcorp -i companies.csv -c "Company Name" -o normalized.csv

# Pipe directly from stdin / curl
cat raw_names.txt | normcorp > output.csv

# Export directly to Excel with native formula helpers (=LEFT(B2, 25))
normcorp -i leads.csv -c "Account Name" -o enriched_leads.xlsx --excel
```

### 2. Python API

```python
from normcorp import EntityNormalizer

# Single record normalization
entity = EntityNormalizer.normalize("Standard Chartered Pte. Ltd.")

print(entity.cleaned_name)  # "Standard Chartered"
print(entity.match_key)  # "STANDARDCHARTERED"
print(entity.detected_suffix)  # "LTD"
print(entity.soundex_key)  # "S353"
print(entity.prefix_15)  # "STANDARDCHARTER"

# Streaming batch normalization (generator)
raw_names = ["Alphabet Inc.", "Siemens AG & Co. KGaA", "Heineken B.V."]
for record in EntityNormalizer.batch_normalize(raw_names):
    print(record.match_key, record.soundex_key)
```

---

## Multi-Jurisdiction Suffix Coverage

`normcorp` includes priority-ordered, precompiled regex tokenizers covering major international entity structures:

| Jurisdiction | Suffixes Handled | Standard Canonical Form |
| :--- | :--- | :--- |
| **Singapore / SE Asia** | `PTE. LTD.`, `PVT LTD`, `PT. LTD.`, `PRIVATE LIMITED` | `LTD` |
| **Malaysia** | `SDN BHD`, `SENDIRIAN BERHAD` | `BHD` |
| **United States** | `LLC`, `LIMITED LIABILITY CO`, `INC`, `CORP`, `COMPANY` | `LLC`, `INC`, `CORP`, `CO` |
| **United Kingdom & Commonwealth** | `LTD`, `LIMITED`, `PLC`, `PUBLIC LIMITED COMPANY`, `LLP` | `LTD`, `PLC`, `LLP` |
| **DACH (Germany, Austria, Switzerland)** | `GMBH`, `AG`, `KG`, `GESELLSCHAFT MIT BESCHRÄNKTER HAFTUNG` | `GMBH`, `AG`, `KG` |
| **Netherlands / Belgium** | `B.V.`, `BESLOTEN VENNOOTSCHAP`, `N.V.` | `BV`, `NV` |
| **France, Spain, Italy** | `S.A.`, `SOCIEDAD ANÓNIMA`, `SOCIÉTÉ ANONYME`, `S.R.L.`, `S.A.S.` | `SA`, `SRL`, `SAS` |
| **Philippines** | `INC`, `CORP`, `OPC` (One Person Corp), `CO` | `INC`, `CORP`, `OPC` |

---

## Performance & Benchmarks

Benchmarked on Apple M-series hardware across 100,000 corporate records:

| Pipeline Engine | Execution Time | Memory Overhead | Complexity |
| :--- | :--- | :--- | :--- |
| **`normcorp` (Streaming)** | **1.28s** | **< 15 MB (Constant $O(1)$)** | **$O(N)$** |
| Naive Pandas `.apply()` | 3.45s | ~240 MB (Full dataframe load) | $O(N)$ |
| Probabilistic Levenshtein ($N^2$) | > 45 minutes | Heavy cache growth | $O(N^2)$ |

---

## Development & Testing

```bash
# Clone the repository
git clone https://github.com/jgmchavez-22/normcorp.git
cd normcorp

# Set up development environment
pip install -e .[test,dev,excel]

# Run automated test suite with coverage
pytest --cov=normcorp --cov-report=term-missing

# Run code quality checks
ruff check .
ruff format --check .
mypy src
```

---

## License

Distributed under the **MIT License**. See `LICENSE` for details.

Developed with precision by **Jan Gabriel Chavez** ([@jgmchavez-22](https://github.com/jgmchavez-22)).
