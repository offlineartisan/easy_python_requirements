# Flow Ledger — `tjdevries/easy_python_requirements`

## License & Policy Gate
- Root license: MIT; target files (`util.py`, `update.py`, `parsed.py`, `report.py`): MIT, no copyleft headers.
- AI policy: none declared; standard AI disclosure included in every PR body.
- Open PRs touching target files: none.

## Proved Rattle Crates (x86-64 Linux)
- `//base:epr_base` (`epr_base_test`): `#![total]`, `proved = True`, **0 axioms**, **0 `unproved`**, PASSED.
- `//opt:epr_opt` (`epr_opt_test`): `#![total]`, `proved = True`, **0 axioms**, **0 `unproved`**, PASSED.
- `//:epr_bridge` + `//:libepr_rattle.so`: built (`-O3`, whole-program), 6 exported C ABI symbols.
- Planted-bug check on Rattle `epr_opt`: changing `let limit = n - m;` to `let limit = n - m - 1;` rejected by proof checker (`find_source_window_opt-overflow_sub-limit-2-goal`); restored to GREEN.

## Direct Python `ctypes` FFI Parity & Timing (Pinned CPU-0, AMD Ryzen 9 7900X3D, Python 3.14.10, 25 rounds)
- `FFI_PARITY`: PASS (all docstring & source-window cases match `base == opt == Python`).
- `parse_doc_markers` (248 tags): `rattle-base` 1298.0 ns vs `rattle-opt` 1252.0 ns (`1.04x`).
- `find_source_window` (500x5 EOF): `rattle-base` 1450.3 ns vs `rattle-opt` 744.7 ns (`1.95x`).

## Correctness Fix Branch (`fix/source-lines-and-explore-path`)
- Recorded RED on unmodified `upstream/master` (`2bf905f`):
  - `test_get_source_lines_eof`: `AssertionError: (None, None) != (43, 52)` on `ThirdClass` at EOF.
  - `test_explore_folder_relative`: `TypeError: the 'package' argument is required to perform a relative import for '.home...mock_functionstest_example_1'` (missing `os.sep` + absolute `FileFinder.path` on Python 3.12+).
- Fixed and verified GREEN (all 45 tests pass in combined series check).

## Optimization Branch (`opt/parse-doc-and-fileinfo`)
Pinned CPU-0 (`flock /tmp/rattlecage-bench-cpu0.lock taskset -c 0`, AMD Ryzen 9 7900X3D, CPython 3.14.10, 25 interleaved rounds after 50 warm-up calls):

| Workload | Upstream (`2bf905f`) | Native Backport | Speedup |
|---|---:|---:|---:|
| `index_containing_substring` (200 lines, early hit) | 3.99 us | 0.25 us | 15.79x |
| `FileInfo.__init__` (`FirstClass`) | 57.12 us | 40.26 us | 1.42x |
| `parse_doc` (150-line docstring, miss) | 29.89 us | 23.31 us | 1.28x |
| `index_containing_substring` (200 lines, miss) | 5.18 us | 4.27 us | 1.21x |
| `parse_doc` (153-line docstring, valid) | 39.79 us | 38.08 us | 1.04x |
