# Target Sheet — `tjdevries/easy_python_requirements`

## 1. Repository & Upstream Policy
- **Upstream:** `https://github.com/tjdevries/easy_python_requirements` (default branch: `master`, base commit `2bf905f`)
- **Fork:** `https://github.com/offlineartisan/easy_python_requirements`
- **License:** MIT (`LICENSE` root file, Copyright (c) 2016 TJ DeVries; zero copyleft headers in source files)
- **AI policy / CONTRIBUTING:** None in repository (`CONTRIBUTING.md`, `.github/` absent)
- **Open PRs:** None (`[]`)
- **Coding conventions:** Python 3, 4-space indentation, single-quoted strings, pytest/unittest-style `test_*.py`

## 2. Intended Execution Environments & Build Matrix
| Target | Hot-Path Backend | Runtime / Arch | Verification Method |
|---|---|---|---|
| Python 3 (CPython) | Pure Python stdlib (`inspect`, `pkgutil`, `json`) | CPython 3.14.10 on x86-64 Linux (AMD Ryzen 9 7900X3D) | Native (`run`) |
| Rattle x86-64 reference | Compiled `libepr_rattle.so` (`-O3`, whole-program) | x86-64 Linux via `ctypes` | Native (`run`) |

## 3. Configuration Options
| Option | Default | Effect |
|---|---|---|
| `config['requirement_begin']` | `'TEST DESCRIPTION BEGIN'` | Opening docstring marker |
| `config['requirement_end']` | `'TEST DESCRIPTION END'` | Closing docstring marker |
| `config['requirement_info']` | `'TEST INFO:'` | JSON metadata line marker |
| `explore_folder(..., recursive=True)` | `True` | Recurse into sub-packages |

## 4. Shipped-Build Impact Truth Table
- `easy_python_requirements/util.py` (`get_source_lines`, `index_containing_substring`) — called directly by `update_class`, `parse_doc`, and external callers.
- `easy_python_requirements/update.py` (`explore_folder`) — called by `Report.__init__` and `update_folder`.
- `easy_python_requirements/parsed.py` (`FileInfo.__init__`, `parse_doc`) — called on every `Parsed.parse()` and `ReportObject.__init__`.
- `easy_python_requirements/report.py` (`Report.to_markdown`) — called when rendering Markdown reports.

## 5. Exactness Contract
- **Regime A (Exact discrete / string / index semantics):** 0 differences on all valid inputs; bug fixes are split onto their own branch (`fix/source-lines-and-explore-path`) separate from optimizations (`opt/parse-doc-and-fileinfo`).

## 6. Role of Rattle
- `rattle_opt/base/` (`epr_base`) and `rattle_opt/opt/` (`epr_opt`) are `#![total]`, `proved = True`, 0 axioms, 0 `unproved`.
- Models exact index semantics for 3-pass vs 1-pass docstring marker scanning (`parse_doc_markers`), short-circuit first-match search (`find_first`), and inclusive EOF boundary window search (`find_source_window`).
- Native Python patches contain zero Rattle files or dependencies.
