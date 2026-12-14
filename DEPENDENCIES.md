---
this_file: DEPENDENCIES.md
---

## Conditional installer requirements

Only conditional installer requirements use `packaging==26.3` in an external uv-managed Python environment. FontLab itself imports only the standard library; no permanent project dependency was added. An unavailable helper fails before sibling execution.

# Dependencies

## Runtime

None. The package uses only the Python standard library, so it installs into
FontLab's Python 3.11 without pulling in anything else. The native `fontgate`,
`fontlab` and `PythonQt` modules (used by later native pens) belong to FontLab
itself and are imported lazily inside functions.

## Scripts only

The user-facing Scripts and README examples require `fontlab-fly` with the
`fly.pens` alias. Install Fly separately in the script environment; it is not
a Pens runtime dependency because Fly itself depends on Pens. Host-free script
tests supply a Fly namespace double pointing at the real Pens modules.

## Test only

| Package      | Why                                                                                                                                                                                                                                                                   |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `pytest`     | Test runner.                                                                                                                                                                                                                                                          |
| `pytest-cov` | Enforces the 80% coverage gate.                                                                                                                                                                                                                                       |
| `fontTools`  | Parity oracle. The tests compare our recordings, bounds and areas with the fontTools pens of the same name, and use `floatToFixedToFloat` in one ported rounding test. `src/` imports it only optionally: when it is installed, `PenError` subclasses its `PenError`. |

`fontPens` and `ufoLib2` are not used. `test.sh` installs the test packages unpinned through `uv run --with`.

## Documentation only

ProperDocs builds the site with fly-january 0.4.0 or later (remote theme assets). The Python 3.13
docs environment installs its hash-locked packages from `src_docs/requirements.txt`.
