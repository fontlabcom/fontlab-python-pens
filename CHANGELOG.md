---
this_file: CHANGELOG.md
---

## 1.0.24 — 2026-12-30

- Every pushed `vX.Y.Z` tag now makes the GitHub release and publishes to PyPI. Before, a tag alone did nothing and `./publish.sh` had to start the workflow.
- `build.py`, `release.py` and `publish.py` replace the shell scripts. `release.py` builds before it pushes, so a build that fails is not published. `publish.py` also waits for PyPI and repeats a failed release.
- The release workflow accepts only an existing tag on `main`. Before the upload it runs the CI tests, installs the wheel on Python 3.11 and 3.14 and checks its version.
- The CI workflow runs the tests on Python 3.11 to 3.14.
- hatch-vcs writes `__version__.py` into the package at build time; Git ignores the file.

## 1.0.23 — 2026-12-24

- Rewrote the agent guide and cleaned TODO and PLAN to the open work.
- Moved the entries that had already shipped from "Unreleased" to "Through 1.0.20".
- Confirmed that the 1.0.21 release is on GitHub and PyPI and that the SHA-256 digests of the two distributions match. Removed that open task.
- Dropped the hook result for the 1.0.19 revision (later releases passed their CI) and the Fly 0.2.1 stylesheet hashes (the site now uses the remote 0.4.0 theme). The documentation workflow passed for 1.0.21.

## 1.0.22 — 2026-12-23

- Rebuilt the generated site.

## 1.0.21 — 2026-12-23

- The installer now updates Instamix to 1.0.21 or later, which never deletes the user’s own links or folders.

### 2026-12-23 — Smart-corner defaults

- Check both defaults after writes and report failed restores. Added three regression cases, updated the guides and removed the unused private script and tracked installer cache.
- Tested restoration when FontLab changes an omitted field, rejects the restore or stores the wrong value during the restore, using a simulated host.

### Documentation

- Rebuilt the generated site with the remote Fly theme already configured in v1.0.20 (`b9e39c9`).
- Recorded both Fly 0.2.1 stylesheet hashes and rebuilt the site (`6980704`). The committed stylesheets matched the retained hashes, and the work log recorded 36 passing documentation tests.

## 2026-11-18 — Issue 271 installer source alignment

The generated installer matches the reviewed Instamix 1.0.18 template: it requires
conflict preflight support, selects compatible local wheels and reports completed
work before an installation failure. Exact reviewed-template byte parity and import-sentinel/wheel-order smoke checks pass. Existing focused installer tests pass (exit 0, 0.63 seconds).
Consumer integration, released archives and native execution remain separate checks.

## Through 1.0.20 — 2026-12-14

- The documentation now uses fly-january 0.4.0 or later (remote theme assets).
- The documentation theme now requires fly-january 0.3.0 or later.
- PyPI Trusted Publishing: the project owner must configure or confirm the publisher for `fontlabcom/fontlab-python-pens`, workflow `release.yml`, environment `pypi`. Run `./publish.sh` to dispatch it.
- Issue 271: v1.0.19 shipped from `5e187c3` (CI run `44411145065`, release run `44411613055`). The wheel and sdist matched across GitHub and PyPI. Both carried the tagged LICENSE and NOTICE, and the sdist contained the tagged installer byte-for-byte.
- The Fontport, Glyport and App pre-push gates each ran all 857 Pens tests at 95.76% coverage (consumer revisions `54ffe80` and `87f39f4`, App gate recorded in `89611c4`).
- In FontLab 9.1.9813, native stroke expansion produced one contour on each of two masters, and round/square caps survived save and reopen (`4c44bb6`, `a5cb73a`).
- A 45° nib rotation survived VFJ save and reopen (`a750eaf`). Copy/Paste Style still needs a manual check.
- Site now uses the fly-january 0.2.1 theme (chrome: fontlab).
- `install.vfpy` is now the stub from fontlab-python-instamix 1.0.15. It replaces an
  installed instamix older than 1.0.13 and puts the old copy back if the upgrade
  fails; linked checkouts and local builds are kept. A download that fails for
  lack of root certificates (FontLab 9 for macOS) is retried with the system curl.
- `set_smart_corner_parameters` writes the previous values back before raising
  `PenError` when FontLab stores something other than the request.
- The `native=` keyword of `smart_corner_parameters` and
  `set_smart_corner_parameters` is documented in their docstrings and on the
  strokes page (issue 253, task 4 round 3).

## 2026-11-17 — Smart-corner defaults: font argument and stricter checks (issue 253, task 4 round 2)

- `smart_corner_parameters(font)` and `set_smart_corner_parameters(font, ...)` now take
  an `fgFont` (`fl.CurrentFont()`) or an `flPackage`; inside FontLab the check is
  `isinstance(font, fontlab.flPackage)` and an `fgFont` is wrapped with
  `flPackage(font)`. Verified in FontLab 9.1.9813: the wrapper has the same
  `fgId` and object id as the current package, and a write through it reaches it.
- The setter rejects bools and non-numbers (`TypeError`) and non-finite values,
  curvature outside 0 to 1 and negative ink-trap length (`ValueError`) before any
  write. A call without fields writes nothing. After the write it compares the
  stored values with the request and raises `PenError` on a mismatch. FontLab
  9.1.9813 itself stores -0.5, 1.5 and -3 unchanged, so the bounds are the
  package's own.
- Formatting only: `ruff format` applied to the 18 files that `ruff format --check`
  reported (separate commit).

## 2026-11-17 — Smart-corner defaults API and native follow-up checks (issue 253, task 4)

- New `smart_corner_parameters(font)` and `set_smart_corner_parameters(font, *, curvature=None, inktrap_len=None)` read and set `flPackage.smartCornerParameters`
  (curvature and ink-trap length). The setter validates finite values before any
  write, writes one dict and returns the values read back. Hosts without
  `inktrap_len` raise `UnsupportedStroke` (fl#8628).
- Native checks in FontLab 9.1.9813 on a copy of a test font: nib rotation 45 from
  `new_stroke` survived VFJ save and reopen (fl#8627); an ink trap (-20) on four
  corners kept its radii; the package write 0.5 / 7 was saved on the key master
  and read back after reopen. The new functions, loaded from source in
  FontLab, read 0.5 / 7, set 3 and 0.6 with read-back, refused an infinite value
  without writing, refused a glyph with `TypeError` and restored the old values.
- Reported fl#8665: `restoreHistoryState` returns True and moves the counter but
  leaves the outline. Added a native repro of the expanded-outline join flip to
  fl#8654.

## 2026-11-17 — Per-node smart corners fix and native Undo/save checks (issue 251, R2)

- `add_smart_corners(..., nodes=...)` now rounds every requested corner. The first
  corner makes FontLab clone the outline into a smart-corner source, so the other
  node objects went stale and were refused; each node is now found again by
  contour and node index in `smartCornerSource()`. Only `True` results count; a
  `None` result from `addSmartCorners` counts as zero.
- Verified live in FontLab 9.1.9813: per-node corners 0 and 2 (radius 30) and an
  ink trap (-20) on corner 1 in both masters of glyph I; the app's Undo and Redo
  stepped through stroke creation and expansion, pen parameters included; a
  saved and reopened copy kept the stroke's pen parameters (thickness, contrast,
  rotation, round join, round/square caps) and smart-corner radii 40.
- Known limits: the saved `stroke.join` of an expanded outline can differ from the
  live value (fl#8654, fl#8630); glyph `restoreHistoryState` moved the counter but
  not the outline.

## 2026-11-17 — Strokes and smart corners from zero (issue 251)

- `new_stroke(style, drawing, *, expand=False, native=None)` creates a detached,
  stroked `flShape` from a point-pen drawing (callable, `RecordingPointPen` or its
  value) and a `StrokeStyle`; nothing has to be copied from an existing pen.
- `add_smart_corners(shape, radius=20, *, smooth=False, nodes=None)` adds FontLab
  smart corners (negative radius: ink trap) and raises `UnsupportedStroke` (fl#8628)
  on hosts without the binding.
- New `Scripts/Contours/New Stroke Demo.py`: one centerline, a live stroke on every
  master, thicker per master, with contrast, rotation and round caps where supported.
- Verified live in FontLab 9.1.9813 (i2-lato, glyph H, two masters, edits removed):
  a fresh `flShape` took full `penParameters` (thickness, contrast, rotation, join,
  caps); `expandStroke()` produced compatible one-contour outlines in both masters;
  `addSmartCorners(40)` added four corners to a from-zero rectangle. Not checked:
  Undo/Redo, save-and-reopen, nib rotation persistence (fl#8627).

## 2026-11-17 — Guarded common installer source candidate

Copied the exact canonical common template shipped with Instamix 1.0.11.
Provider reuse now requires migration/rollback capabilities and entry context is
checked before bootstrap. Legacy rollback requires 1.0.9 or newer; the entry
guard originated in 1.0.10, and shared-layout venv reuse requires 1.0.11.
No package metadata, dependency floors, scripts, bundles or licences changed.
This supersedes earlier shared-installer source notes; historical checks retain
their dated scope.

Compile/AST and exact-template byte checks qualify source only. No installer,
provider, readiness harness, test, package build or native operation ran.
Consumer execution, owner recovery and delivery remain held. Required broad
cohort/suite, release, installed and Windows/native gates remain open.

## Unreleased

- Documentation website at https://code.fontlab.com/fontlab-python-pens/, initially built
  like the GrabLab site: ProperDocs + MaterialX with the light fltheme26 theme,
  sources in `src_docs/`, generated output in `docs/` (Pages serves `main:/docs`).
  Pages: installation, using pens, FontLab targets, strokes, scripts,
  development and limits, licence. `.github/workflows/docs.yml` rebuilds and
  checks the output on every main commit; `tests_docs/` holds 36 site tests.

## 1.0.8 (2026-11-16)

- `install.vfpy` is now the short fontlab-instamix stub. It installs
  fontlab-instamix from PyPI when it is missing, then installs this checkout from
  its `[tool.fontlab-install]` table. The large legacy installer is gone.
- `tests/test_installer_archive.py` tests the stub, the install table and the sdist.
- README describes the stub install.

## 2026-11-15 — Shared installer source alignment

Copied the reviewed shared installer exactly: dependency constraints and managed origins remain protected; inactive conditional dependencies are filtered before sibling execution in the resolver target Python. FontLab imports remain standard-library-only. Package identity, runtime APIs, dependency declarations, scripts, bundles and legal files are unchanged. Existing source-archive installer selection is retained.

Focused checks: 7 passed in 0.55s. This qualifies the local source candidate only. Independent review, combined-main/full delivery gates, genuine release/downloads, installed provider closure and admitted FontLab/native workflows remain separate. No owner-folder installation or native operation ran.

## 2026-11-15 — Shared installer source and archive input

- Use the reviewed shared installer that preserves declared dependency constraints, protects managed origins and refuses unverifiable no-uv installations; keep Pens-specific metadata and zero library runtime dependencies.
- Include the standalone `install.vfpy` in source archives. The actual archive regression reproduces its omission before the allowlist change and checks exact installer bytes and genuine PKG-INFO version afterward; all seven focused package/archive checks pass.
- This qualifies the local source candidate only. Release, installed-provider/cohort and native acceptance are separate; shared false-marker sibling staging remains open.

## 2026-11-14 — Functional work order documented

- Added the owner's functional-progress-first guidance and repository-specific priorities, including cross-package compatibility and a later detailed testing pass. Existing mandatory hooks, holds and unfinished work remain in force.
- This change updates guidance and planning only; it establishes no new runtime, installed, native or release result.

## 2026-11-13 — Issue 255 verified release qualification

- [fontlab-python-pens v1.0.5](https://github.com/fontlabcom/fontlab-python-pens/releases/tag/v1.0.5) is released at `e80672ff2d51e2fec77f4b73f0c7e01d93b9a37f`. Reviewed main/tag delivery, applicable CI and actual downloads match the qualified artifacts.
- All 12 Scripts and runnable README examples use Fly while the Pens library stays dependency-free.
- 869 source tests and all 12 complete changed-script coverage gates pass. Independent artifact review, genuine wheel/sdist ordinary installation and actual release downloads are qualified; real Pens child identity and exports are preserved.
- Ordinary external installation is qualified; installed FontLab/native acceptance remains unproved under D43. Consumer setup still requires separately installing matching Fly >=1.3 in the same interpreter. Provider source installers do not automatically supply or enforce this prerequisite; no reverse mandatory Fly dependency is claimed.

# Changelog

## 2026-11-13 — Issue 255 Fly script source migration

- Route all 12 user-facing Scripts and three runnable README examples through
  `fly.pens`; Scripts access the native API through `fly.fl` with their existing
  local binding. Document separate current-Fly installation, keeping Pens library
  source and zero-runtime-dependency metadata unchanged.
- Retain all fake-host geometry/history/refusal assertions through a Fly namespace
  double using real canonical Pens modules; add 12 script import regressions.
- Source checks on arm64 Python 3.11: unchanged baseline 857 passes; migrated
  source 869 passes, 95.76% coverage with the unchanged 80% gate; Ruff 0.16.7 clean.
  Reviewed Fly source preserves canonical Pens root/reader identity and runs the
  README recording example. Native identity uses a fake provider only.
- Graph change analysis retains dynamic-call limitations, checked against current
  source. Independent review, integration, release/installation and native
  acceptance are separate and remain open; the existing host fence stays active.

## 2026-11-12 — D46 documentation pass (Issue 250)

- Landed this session, all on `main`: `install.vfpy` synced with the App installer for Extensions bundles (`0bc7884`, App `5cac0d6`, Issue 254); M-10 install sync without the unreachable blocked skip (`668de30`); App gate pens wiring closed in TODO (`89611c4`); `v1.0.2` recorded as tag-only, superseded by published `v1.0.3` (`a2efd35`).
- README install example now names `v1.0.3`. PLAN no longer lists the `v1.0.0` tag as future work. TODO adds the Issue 254 native check. WORK.md is a short status note; its previous bytes are archived on the owner's data volume (sha256 `07f3661f972b5f4dede921f0a10e3b78e3abc2d331e7c4190e00f16171e8327a`, 3,284 bytes).
- No code changed.

## 2026-11-12 — install.vfpy matches the App's installer, with Extensions bundle support (Issue 254)

- `install.vfpy` is now byte-identical to `fontlab-fontlabapp/install.vfpy` (pushed in App `5cac0d6`).
  The new code places `[tool.fontlab-install] extensions` bundles; this repository declares none, so
  installs behave as before. `tools/check_install_copies.py` in the App compares the copies by sha256.

## 2026-11-12 — v1.0.2 recorded as a tag-only release (Issue 250)

- Tag `v1.0.2` (292dbf5e, with-block segment-pen fix) stays tag-only: it has no GitHub release and none will be published. The published release [v1.0.3](https://github.com/fontlabcom/fontlab-python-pens/releases/tag/v1.0.3) (89611c47) supersedes it and contains its fix. Closes the TODO row "Publish the GitHub release for tag `v1.0.2` … or record why it is a tag-only point release".

## 2026-11-12 — Pens suite in the App pre-push gate (Issue 250)

- `.metaswarm/repos.sh` (sha256 `8e6a4cb23c34bd96157b76d436340d2047dcf2d30457665037baf22db03dd9e3`)
  now runs `run_pens_suite` after the App suite, as for Fontport and Glyport; an App
  failure returns before the pens suite. Real App gate: 15203 passed, 22 skipped,
  then pens 857 passed at 95.76% (80% floor), Suite exit 0. Closes the two App
  gate-wiring TODO rows.

## 2026-11-12 — Installer: unreachable blocked skip removed (Issue 250, review M-10)

- `install.vfpy` synced byte-identically from App (sha256 `2eb71691…` → `bbe8104e…`):
  `remove_old_dist` drops the `path.name in blocked` skip. Every blocked top-level
  name is also held, and a non-empty held refuses before anything is deleted, so the
  skip never ran. App's `tests/test_install_superseded.py` pins that invariant.

## 2026-11-11 — Pens suite in the Fontport and Glyport pre-push gates (Issue 250)

- The workspace gate recipe (`.metaswarm/repos.sh`) now runs this package's suite (80% coverage floor) after the Fontport and Glyport suites. Real pre-push gate runs on the merged trees: Fontport 5110 passed then pens 857 passed at 95.76% (pushed 54ffe80), Glyport 7434 passed, 7 skipped, then pens 857 passed at 95.76% (pushed 87f39f4).
- App is not wired yet, so the two gate-wiring TODO rows are narrowed to the App case rather than closed.

## 2026-11-11 — v1.0.0 and v1.0.1 tags and releases verified (Issue 250)

- `git ls-remote origin refs/tags/v1.0.0` gives db6b4557 ("docs: release documents for 1.0.0"), and `refs/tags/v1.0.1` gives 6dbb88de. Both commits are ancestors of `origin/main`.
- `gh release view v1.0.0`: published 2026-11-09T03:27:46Z, not a draft. `gh release view v1.0.1`: published 2026-11-10T21:47:05Z, not a draft, marked Latest.
- Closes the TODO row "Tag `v1.0.0` on `main` and publish the GitHub release". The later tag v1.0.2 (292dbf5e) exists on `main` but has no GitHub release.

## 2026-11-11 — Consumer locks stay path-editable (owner decision, Issue 250)

- Owner decision (2026-11-11): Fontport, Glyport and the FontLab App keep the path-editable `[tool.uv.sources]` entry for `fontlab-python-pens`, with no version pin and no git tag reference. Their lock files therefore record an editable path and are not refreshed against `v1.0.0`; the TODO row for that refresh is removed and PLAN item 1 records the decision.
- Fontport and Glyport gates will run this suite (80% coverage floor) after their own suite once the reviewed `repos.sh` change and their wiring commits land; that is tracked in their TODO. The FontLab App gate is not wired yet (TODO row).
- Decision source: owner, owner answer to team-lead, Issue 250 controller session, 2026-11-11.

## 2026-11-11 — install.vfpy synced to the App WP11A installer (Issue 250)

- `install.vfpy` is now byte-identical to fontlab-fontlabapp 79f7485 (WP11A): it records file hashes in `install.log`, removes only superseded files whose current hash matches the logged hash, keeps edited ones and reports them, refuses entries with `..` or outside the data folder and any unowned entry in the old RECORD, and supports `FONTLAB_INSTALL_DRY_RUN`. Verify with `tools/check_install_copies.py` in the App repository. The native reinstall check is owner-run and stays open in the App TODO.

## 2026-11-11 — Segment pens clear the open contour on a failed with-block (Issue 250)

- M-2: `FontGatePen` and `FlPen` set `contour = None` when a `with` block exits
  on an exception, so a later `close()` on the reused pen no longer raises
  "Unfinished contour". Tests: `test_segment_pen_when_exception_inside_with_then_open_contour_state_is_cleared`
  and `test_flpen_when_exception_inside_with_then_open_contour_state_is_cleared`.
- M-1 was stale: `FontGatePointPen`/`FontGatePen.addComponent` always raise
  `ComponentError` (glyph-level components), also after `close()`; pinned by
  `test_add_component_when_pen_closed_then_component_error_names_glyph_level`.

## 2026-11-11 — CI workflow (Issue 250)

- First hosted run of `ci.yml` is green: run 43031352878 on `292dbf5`.
- Add `.github/workflows/ci.yml` (ubuntu-latest, Python 3.11, runs `./test.sh`: tests plus the 80% coverage gate) on push and pull request to main. macos-14 was rejected by the hosted runner pool ("macos-14-arm64-us-default is not supported"), so the job runs on ubuntu-latest. First hosted run on 3bb17ae: success.

## 2026-11-11 — with-block fix gate counts (Issue 250)

- Landed a7a479d on main: full suite 854 passed, 0 failed, 96% coverage; Ruff 0.16.7 clean. Repo has no CI; the pre-push gate is the only check. Follow-ups M-1 and M-2 are open in TODO.

## 2026-11-11 — Issue 250 recorded counts and CI status

- Full suite on current main (`60e6a69`), `uv run --python 3.11 --with-editable . --with fonttools --with pytest --with pytest-cov pytest --cov=fontlab_pens`: 846 passed, 0 failed, 96% coverage (1,903 statements). The 7 failures recorded in the lint-round entry (711 passed, 95.02%) were the same pre-existing subprocess import failures from a non-installed checkout; they are gone with the editable install, not fixed by lint changes. Earlier lint-round pushes were gated by the local pre-push hook only.
- This repository has no CI: `.github/workflows` does not exist, so no exact-SHA CI evidence is possible. Tracked as an open TODO.

## 2026-11-11 — Issue 250 test environment qualification

- The seven inherited subprocess failures were environmental: the test interpreter must install this checkout (the recipe's `--with-editable`). Full suite via the workspace recipe: 718 passed. README documents the requirement; no production or test changes.

## 1.0.8 (2026-11-16)

- `FontGatePointPen` and `FontGatePen` now work as context managers, like
  `FlPointPen` and `FlPen`. FontGate pens still write each contour at its
  `endPath`; `close()` and a clean `with` exit raise `PenError` for an
  unfinished contour, and drawing after close raises `PenError`. If the block
  raises, the open contour is dropped, finished contours stay written and the
  exception propagates. `FontGatePen.pointPen` is now set. In FontLab 9.0.9808,
  `-0.0` coordinates read back from pen writes come from the native
  `flContour` constructor, not from the pens, so the write path is unchanged.

- Add eight short `Scripts/Pen Basics` examples modelled on the RoboFab pen
  how-tos: drawing, printing, counting, measuring, recording, filtering and
  flattening on the current glyph. All eight ran in FontLab 9 on a test font.

- Add immutable stroke/cap styles, Proteus variant conversion, QPen application,
  capability-gated full strokes/expansion, staged multi-layer stroke plans and
  recording compatibility checks. Unsupported legacy-host fields fail before
  shape mutation; plans resolve and prepare targets before live commits.

- Replace detached report demos with current-glyph Recording, Transform and
  Measurements scripts; add a Stroke Plan demo using QPen-compatible defaults.
  Drawing scripts enroll history and notify once; Measurements prints to Output.

- Add fake-host tests for variants, validation, both capability paths, mutation
  refusal, history/failure handling, compatibility and every demo entry point.

- Writes `join` as an integer and both caps explicitly when `penParameters`
  exists, because FontLab misreads join names
  ([fl#8630](https://github.com/Fontlab/fl/issues/8630)). Applies native
  parameters before the QPen, so a refusal leaves the shape unchanged.
  `expand_stroke` raises `PenError` when FontLab reports a failed expansion.
  Legacy hosts compare scaled values. The Stroke Plan demo refuses a non-master
  active layer, and the Transform demo counts contours by their closing operation.

- Update `install.vfpy` to the shared workspace installer.

- Offline Python 3.11 gate after merging with main: 846 tests pass, 95.64%
  overall coverage and 100% for the stroke module; broad Ruff is clean. An independent review found two high-severity and
  three medium-severity issues, all fixed here.

- FontLab 9 native check (owned in-memory glyph, no document touched):
  `apply_stroke` turned a NoPen shape into a solid 33-unit round-join stroke with
  miter limit 5, and refused `contrast` without changing the shape. `apply_plan`
  copied the open centreline into `Bold` with a 60-unit stroke, skipped the closed
  contour and left `Regular` unchanged. This build has no `penParameters` or
  `expandStroke`; those paths are covered only by fakes until Fontlab/Proteus#13
  ships.

- FontLab 9 open-font check: `CurrentGlyph()` returns a FontGate glyph, so
  every script now wraps it with `flGlyph(CurrentGlyph(), CurrentFont())`.
  All eight Pen Basics scripts ran on Lslash in `Lato3Upr2Ma.vfj`; Bounds and
  Area draws components as outlines, and Undo restored the glyph.

## 2026-11-10 — live font editing rule (Issue 250, D44)

- AGENTS.md: agents test and edit the font open in FontLab 9, starting from the Desktop VFJs, and may save them.

## 2026-11-10 — Issue 250 Ruff lint debt

- Clear all 72 Ruff 0.16.7 findings across 19 files (72 before, 0 after):
  safe fixes, equivalent string formatting, context-manager annotations,
  explicit class variables and simplified condition/context syntax.
- Keep one justified `BLE001` suppression in `tests/test_parity.py`: the
  fontTools parity oracle deliberately compares any exception type.
  Public exports and Ruff configuration are unchanged.
- Run the full pytest coverage payload from `test.sh` before and after with
  an existing Python 3.11 environment: baseline 709 passed and final 711 passed (two added numeric-formatting
  regression cases), with the same 7 failures and 95.02% coverage
  (80% gate passed). All seven unchanged failures are package
  import failures in subprocesses because this worktree is not installed;
  five use isolated Python (`-I`). No new test failures.
- Run `python -m pytest -q --cov=fontlab_pens --cov-fail-under=80 tests` and
  the existing uv-managed Ruff executable's `check .`; `uvx` itself cannot
  acquire its cache lock in this sandbox. Do not run `test.sh`'s editable
  installation because this round prohibits installs. Additional Transform
  output checks cover integers, negative zero, precision, exponents, infinity
  and NaN. Decimal/Fraction parity regressions first fail, then pass after
  retaining the original float coercion for `%g` formatting. No whole-file
  formatting or native FontLab checks.

## 2026-11-10 — Issue 250 documentation round

- AGENTS.md describes the delegation, integration and release workflow.
- WORK.md reset to the current round; the earlier bytes are archived on the owner's workspace data volume, not public.

## 2026-11-10 — isolated graph guidance proposal

Prepare append-only AGENTS guidance for separate task-owned graph HOME and storage, ordinary-analysis scope and independently reviewed bounded recovery. Preserve existing integration rules and acceptance holds. This documentation proposal records no new runtime, test, native, integration or publication result.

## 2026-11-10 — Proteus lifecycle-test source proposal reconciled

- Publish [the PR12 reconciliation](https://github.com/Fontlab/Proteus/commit/5bca76c79811ede8bca2bdc097366158061c1bdb)
  to its existing draft branch, preserving current master and all three
  upstream commits/103 changed paths. The production focus guard is already
  upstream; this proposal retains only two unchanged prior-PR native test
  blobs and has no production C++ delta against current master.
- Verify the complete remote source tree and ancestry. Distinguish the
  two-test-file actual-master comparison from the PR API's historical `90cf9c0`
  base and 105-file listing; the published body now states both scopes.
- Keep PR12 open, draft and unmerged. Bounded graph results retain C++ impact
  UNKNOWN, callable caps and sampled/truncated flows. Zero exact-head
  checks/statuses/runs is not green CI.
- Keep matching SDK/build-cohort qualification, native compilation/linking,
  full-suite/harness execution, lifetime/shutdown/exit0 and ordinary/canonical
  adoption open. No Pens code, runtime installation or native acceptance
  follows from this source-proposal publication.

## 2026-11-10 — actual-client transport experiment source-qualified

- Complete independent source review of the separate transport experiment:
  954 cases pass; a distinct-path controller repeat passes 217 cases and is
  nonadditive. Keep these experiment counts separate from the package suite.
- Exercise the unchanged actual client and encoder/decoder with fake dispatch
  and host APIs. Select only proven consumed wire fields while retaining the
  complete literal host, operations, controller and approval checks.
- Measure accepted FG requests of at most 32,723 bytes in the full run and
  32,724 in the controller repeat, including bounded escaped/Unicode paths.
  Exactly 32,768 bytes dispatches to the fake sink; greater payloads refuse
  before dispatch. Preserve the original oversized request and earlier
  modeled/static observations as history. No arbitrary-path or mask capacity
  follows from these existing-mode measurements.
- Preserve every original FONT field except the recorded build-metadata
  change, and account separately for the added service layer. Preserve the
  service sequence: 3,814 requests, 19 saved snapshots, six positive modeled
  closes, original 2,151 registry rows, four 615-layer inventories and all 15
  extension categories.
- Retain current native/runtime admission, ordinary/canonical adoption,
  real-mask setup and subsequent literal-source/data growth checks. This
  experiment changes no package code and supplies no native authority,
  installation, publication or whole-goal acceptance.

## 2026-11-10 — reviewed Pens source integrated into main

- Integrate [the reviewed source change](https://github.com/fontlabcom/fontlab-python-pens/commit/59b7c3a593011002ab7bf345973f5a2f168c8809)
  into actual upstream main through the installed Pens pre-push gate.
- Current source suite: 716 passes, including demos, versus the prior 669.
  Independent controller and real pre-push runs repeat the same cases.
  Complete changed-module combined coverage is 186/188 and 106/107, with
  no exclusions and no module below the 80% gate.
- Complete the exact inherited-diagnostic comparison, independent source review
  and controller repetition. Differential lint qualification passed; broad
  Ruff still fails with all 72 findings across 19 files retained as open debt.
- Keep native first-contour failure behavior, publication/re-fetch partial-write
  risk, native subclass behavior and canonical adoption open. No installation,
  native acceptance, release or publication follows from source integration.

## 2026-11-10 — prospective bounded lint policy; verification pending

- Record the adopted policy change for the exact seven-file source cohort.
  It replaces the earlier baseline-first milestone policy; all other gates stay.
- Two new complete executable-pinned Ruff 0.17.4 scans retain exit 1 and the
  same 72 diagnostic records across 19 files, with zero added, removed or
  shifted records. Broad lint still fails; all findings remain open debt.
- Retain the earlier blocked result below. Independent verification and
  controller repetition remain pending; no differential-lint or final source
  qualification is claimed. Native subclass and failure behavior, adoption
  and delivery remain separate.

## 2026-11-10 — staged classification and FontGate contour publication

- Preserve cyclic staged-node results with a bounded seed scan and reverse pass,
  without slicing the input. This bounds classifier work, not contour validation.
- Refuse native-named glyph targets even when an explicit layer/element kind is
  supplied; wrapper targets and lazy native imports remain supported.
- Populate the first detached FontGate shape before publishing it to a layer,
  then retain its stored copy for later contours. Exceptions propagate once.
  A successful publication followed by failed re-fetch can still leave geometry.
- Current source tests on arm64 Python 3.11 pass 716 cases, including demos.
  Complete changed-module combined coverage is 98.94% and 99.07%, without
  exclusions. Native failure behavior, adoption and delivery are separate gates.
- Broad Ruff currently reports 72 identical inherited diagnostics on both the
  untouched main baseline and this source tree; no new diagnostic was introduced.
  The lint qualification blocker remains open.

## 2026-11-10 — verified integration-round guidance

- Record current-main reconciliation in a new isolated successor, preservation
  of concurrent work and exact reviewed staging, combined repository/graph
  checks, independent merge review, required hooks and actual remote proof.
- Keep solved tasks in cumulative history and unfinished acceptance in the
  future queue. Native, installation, adoption, Issue 123 and private Pages
  boundaries remain unchanged. This entry records documentation only.

## 2026-11-10 — service-layer source experiment; native gates retained

- Record a separately reviewed current-reference experiment: 129 input keys,
  126 unchanged values, three reference digests refreshed and unchanged
  executable bodies after path headers. Its 737 source passes and nonadditive
  21-case controller repeat are separate from this package's suite and code.
- Record the reference refresh as source-complete in the experiment's history. Retain current native-cohort and ordinary/canonical adoption,
  actual initial-state approval, full preservation/history/UI/lifetime/SDK and
  normal retirement; preserve all original 2,151/four 615/all 15 denominators.
- Distinguish modeled transaction prechecks from unmeasured actual-data/client
  envelopes. Keep transport qualification, unchanged-cap boundary tests, real
  mask association/flags13 and the five other source gaps open. No mask
  capacity, native authority, package-code delivery or installation is claimed.

## 1.0.0 — 2026-11-09

First release.

### Pen protocols

- The fontTools pen protocol core, ported with zero runtime dependencies:
  base, point, transform, recording, filter, measure (bounds, area,
  point-inside), reverse and rounding pens.
- `QPainterPathPen` and `draw_onoff_contours` in `fontlab_pens.qt`.
- `PenError` subclasses `fontTools.pens.basePen.PenError` when fontTools is
  installed, and `Exception` otherwise. Code that catches the fontTools error
  also catches errors raised by these pens.

### Native pens

- Native pens write to a layer or an element, never to a glyph. Resolve the
  layer first, for example with `layer_of(glyph, master)`.
  - FontGate: `FontGatePointPen`, `FontGatePen` and the
    `fontlab_pens.fontgate` readers.
  - FontLab: `FlPointPen`, `FlPen` and the `fontlab_pens.fontlab` readers.
  - Shared: `ComponentError`, `IncompleteContour` and `layer_of`.
- Native targets are recognised by type name. Native objects are never probed
  or formatted, which can crash FontLab. `FontGatePointPen(target, kind=...)`
  accepts `"layer"` or `"element"` to skip detection for wrappers and test
  doubles.
- Public staging API for adapters that resolve their own target:
  `StagingPointPen` (with `append_contour` and `check_component`),
  `StagedPoint`, `staged_node_kinds`, `FONTGATE_NODE_TYPES` and
  `invert_transform`.
- `FlPointPen` sets smooth metadata through the raw native Smooth bit rather
  than the property setter, which can move neighbouring handles. Input
  coordinates, names, types and unrelated node bits are kept as given.
- Notified `FlPointPen` and `FlPen` writes start layer and glyph history before
  writing and finish it once afterwards, so the first Undo can restore the
  previous geometry. Whole-font history safety is not claimed. Write errors
  are kept; a failure while finishing is chained to them. Notified writes to a bare element and direct writes to an
  automatic layer are refused. A failed write may be partial, and a spent pen
  cannot replay it.
- Layer appends that do not notify keep the raw payload. Cached glyph
  snapshots and dependent expanded views can stay stale until FontLab
  refreshes them.

### Packaging and tests

- hatch-vcs build, `test.sh`, NOTICE and `uv.lock`.
- `install.vfpy` installs the package into FontLab 9 under the extension id
  `com.fontlab.pens`.
- The ported fontTools pen tests, parity tests that compare recordings,
  bounds and areas with fontTools, and native-pen tests on fake doubles that
  enforce the no-probing rule. 662 tests pass with 94.89% line coverage.

## 2026-11-10 — categorized package demos

- Add three functional Scripts-menu demos using detached package data and existing functional category names.
- Include Scripts in source distributions; document optional Fly/App snapshot reporting and host-free result access.
- Add real API result, menu wiring and report-failure tests. Native UI acceptance is separate from offline execution.
