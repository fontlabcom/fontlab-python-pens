---
this_file: DEPENDENCIES.md
---

# Dependencies

## Runtime

None. The package requires Python 3.11 or later. Native operations import
FontLab's `fontgate`, `fontlab` and `PythonQt` modules lazily.

## Installer only

`install.vfpy` uses FontLab Instamix. It checks for the required provider APIs
and uses 1.0.13 as the minimum final version for ordinary installed releases
and local wheels. Pens declares no conditional installer requirements.

## Scripts only

The user-facing Scripts and README examples use `fontlab-fly>=1.3.0`.
Install Fly separately in the script environment. Host-free tests supply a Fly
namespace double pointing at the real Pens modules.

## Test only

| Package      | Why                                                                                                                                                                                                                                                                   |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `pytest`     | Test runner.                                                                                                                                                                                                                                                          |
| `pytest-cov` | Enforces the 80% coverage gate.                                                                                                                                                                                                                                       |
| `fontTools`  | Parity oracle. The tests compare our recordings, bounds and areas with the fontTools pens of the same name, and use `floatToFixedToFloat` in one ported rounding test. `src/` imports it only optionally: when it is installed, `PenError` subclasses its `PenError`. |

`fontPens` and `ufoLib2` are not used. `test.sh` installs the test packages unpinned through `uv run --with`.

## Documentation only

ProperDocs builds the site with the `fly-january-remote` theme. The Python 3.13
docs environment installs its hash-locked packages from `src_docs/requirements.txt`,
including fly-january 0.4.0 and packaging 26.3.
