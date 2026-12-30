---
this_file: README.md
---

# fontlab-python-pens

Draw, measure, transform and reverse outlines in FontLab 9.1 or later without installing fontTools. FontLab Pens implements selected fontTools Pen and PointPen APIs with no runtime dependencies.

[Documentation](https://code.fontlab.com/fontlab-python-pens/)

Parity tests compare recordings for the supported APIs against fontTools.
The native pens for FontGate and `fontlab` layers import their modules lazily,
so you can also use `fontlab_pens` outside FontLab.

## Install

Install FontLab Pens into an activated Python 3.11 or later virtual environment. [PyPI](https://pypi.org/project/fontlab-python-pens/)

```sh
uv pip install fontlab-python-pens
```

To use it inside FontLab 9.1 or later, open `install.vfpy` from a checkout in FontLab
(double-click it or drop it onto FontLab), then restart FontLab. The installer uses
FontLab Instamix. It reuses a compatible installation or looks for a local
wheel before downloading from PyPI. Instamix installs Pens into FontLab's
`site-packages` under the extension ID `com.fontlab.pens`. [FontLab Instamix](https://github.com/fontlabcom/fontlab-python-instamix)

Pens has no runtime dependencies.

## Use

Install FontLab Fly (`fontlab-fly>=1.3.0`) in the same environment to run the
examples and Scripts. They use `fly.pens` for Pens and `fly.fl` for the native
FontLab API. In Python-only code you can import the pens from `fontlab_pens`.

```python
from fly.pens import BoundsPen, RecordingPen, TransformPen

rec = RecordingPen()
pen = TransformPen(rec, (2, 0, 0, 2, 10, 0))
pen.moveTo((0, 0))
pen.curveTo((0, 50), (50, 100), (100, 100))
pen.closePath()
rec.value
# [('moveTo', ((10, 0),)), ('curveTo', ((10, 100), (110, 200), (210, 200))),
#  ('closePath', ())]

bounds = BoundsPen(None)
rec.replay(bounds)
bounds.bounds  # (10, 0, 210, 200)
```

## Native pens: layers and elements

In FontLab a glyph holds layers, and each layer holds elements (shapes). The
native pens and readers take a layer or an element. If you pass a glyph, they
raise `TypeError`. To pick a layer explicitly, use `layer_of(glyph, master)`.

```python
from fly import fl
from fly.pens import FlPointPen, RecordingPointPen, layer_of
from fly.pens.fontlab import draw_points

glyph = fl.flGlyph(fl.CurrentGlyph(), fl.CurrentFont())
layer = layer_of(glyph, "Regular")         # an flGlyph's flLayer
with FlPointPen(layer, notify="Draw") as pen:
    pen.beginPath()
    pen.addPoint((0, 0), "line")
    pen.addPoint((0, 100), "line")
    pen.addPoint((100, 100), "line")
    pen.endPath()                           # one new element on close
rec = RecordingPointPen()
draw_points(layer, rec)                     # components reported via addComponent
```

| Module     | Writers                                                 | Readers                                                             |
| ---------- | ------------------------------------------------------- | ------------------------------------------------------------------- |
| `fontgate` | `FontGatePointPen`, `FontGatePen` (`fgLayer`/`fgShape`) | `draw_points`, `draw`, `draw_contour_points`, `edit_geometry_ready` |
| `fontlab`  | `FlPointPen`, `FlPen` (`flLayer`/`flShape`)             | `draw_points`, `draw`                                               |

How the native pens behave:

- **Writing contours** to a layer adds one outline element per pen session.
  Writing to an element appends contours to that element.
- **Coordinates** are mapped through the inverse target matrix for FontGate
  layers and elements and through the inverse element transform for FontLab
  elements. FontLab layer writes use layer coordinates directly.
- **Identifiers** raise `PenError`, because FontLab stores none.
- **History is opt-in:** `notify="Draw"` requires an attached `flLayer` and
  initializes the layer and glyph history before writing, then notifies once.
  A bare element with `notify` is refused; use its explicitly known layer.
  Nonempty writes to a direct automatic layer are refused, even without notify.
- **Components:**
  - `flLayer` adds a live component element.
  - An element target raises `ComponentError`.
  - Every FontGate target raises `ComponentError`, because FontGate components
    are glyph-level only.

The fast path over the native `fgPen` is not implemented. That pen binds to a
glyph's work shape, which conflicts with the layer/element rule.

## Strokes

`StrokePlan` appends source open contours to named layers with one notification.
`StrokeStyle` validates parameters; unsupported fields raise `UnsupportedStroke` before mutation.

```python
from fly.pens import StrokePlan, StrokeStyle, apply_plan
source = glyph.activeLayer.name
styles = {source: StrokeStyle(thickness=20)}
plan = StrokePlan(styles)
counts = apply_plan(glyph, plan, source=source)
# counts maps each target layer name to its new open-contour count.
```

`new_stroke(style, drawing, expand=False)` creates a stroked element from points
alone, and `add_smart_corners(shape, radius)` adds smart corners; both worked live
in FontLab 9.1.9813. Full strokes and expansion need the native [`penParameters` / `expandStroke`](https://github.com/Fontlab/fl/issues/8626). `apply_stroke` writes the join as an integer, because FontLab misreads join names ([fl#8630](https://github.com/Fontlab/fl/issues/8630)). It also writes both caps explicitly, applies the native parameters before the QPen so a refusal leaves the shape unchanged, and `expand_stroke` raises `PenError` when FontLab reports a failed expansion.
Variants retain rotation, and FontLab 9.1.9813 keeps it across VFJ save and reopen. Copy/Paste Style still needs a check. [FontLab rotation issue](https://github.com/Fontlab/fl/issues/8627)

`smart_corner_parameters(font)` and `set_smart_corner_parameters(font, curvature=..., inktrap_len=...)` read and set the font's smart-corner defaults. The setter checks both values after writing and reports failed restoration in `PenError`. Percentage rounding loses finer stroke precision. Undo/Redo and save/reopen checks for the released Scripts remain open.

## FontLab notes

- A native commit can leave partial geometry if a later write or notification
  fails. A failed FontLab commit closes the pen. Inspect the layer before
  retrying, because a new pen can duplicate geometry. An exception in a FontLab pen's
  drawing block discards staged writes. FontGate writes each contour at
  `endPath()`, so finished contours remain after an exception.
- With default `notify=None`, verified layer appends preserve existing raw
  element payloads. Cached `glyph.fgGlyph` snapshots and expanded dependent
  component views may stay stale until native reconstruction. Fresh per-layer
  FontGate conversion reflects current FontLab shapes without refreshing
  dependent views.
- History initialization makes the first Undo after a notified write restore
  the previous geometry. It does not make whole-font history safe: FontLab's
  notification can change the timestamps of unrelated glyphs, and history is
  scoped to the glyph window.
- FontLab's smooth property setter can move neighboring handles. FlPointPen
  writes the named raw Smooth flag after contour construction to keep supplied
  coordinates unchanged. Advanced G2/Hobby and raw control-node flags are not
  represented by the point protocol's boolean smooth value.
- A closed quadratic contour whose first point is an on-curve `qcurve` with no
  preceding off-curves reads back as `line`. The geometry is identical; FontLab
  stores both as "on".
- To move a FontGate-pen result into the live font, wrap the element:
  `layer.addShape(fly.fl.flShape(fg_shape))` (after `import fly.fl`).
  `flGlyph.fgGlyph` is a detached copy,
  and `flLayer.assignFgLayer` currently raises `IndexError: Unexpected SeqBase<T> length.`

## What is included

| Module      | Names                                                                                                                                                                           |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `base`      | `AbstractPen`, `NullPen`, `BasePen`, `DecomposingPen`, `PenError`, `OpenContourError`, `MissingComponentError`, `decomposeSuperBezierSegment`, `decomposeQuadraticSegment`      |
| `point`     | `AbstractPointPen`, `BasePointToSegmentPen`, `PointToSegmentPen`, `SegmentToPointPen`, `GuessSmoothPointPen`, `ReverseContourPointPen`, `DecomposingPointPen`, `ReverseFlipped` |
| `transform` | `Transform`, `Identity`, `Offset`, `Scale`, `TransformPen`, `TransformPointPen`                                                                                                 |
| `recording` | `RecordingPen`, `RecordingPointPen`, `DecomposingRecordingPen`, `DecomposingRecordingPointPen`, `replayRecording`, `lerpRecordings`                                             |
| `filter`    | `FilterPen`, `ContourFilterPen`, `FilterPointPen`, `ContourFilterPointPen`, `OnCurveFirstPointPen`                                                                              |
| `measure`   | `ControlBoundsPen`, `BoundsPen`, `AreaPen`, `PointInsidePen`                                                                                                                    |
| `reverse`   | `ReverseContourPen`, `reversedContour`                                                                                                                                          |
| `rounding`  | `RoundingPen`, `RoundingPointPen`, `otRound`, `noRound`                                                                                                                         |
| `qt`        | `QPainterPathPen`, `draw_onoff_contours`                                                                                                                                        |

Everything is also exported from `fontlab_pens` itself.

## Building native adapters

Code that resolves its own native target, such as a glyph-level adapter, can
build on the staging layer the native pens use:

| Name                          | Purpose                                                                                                                                                   |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `StagingPointPen`             | Point pen that validates each contour and passes it, complete, to `append_contour(points)`. `check_component(transformation)` validates a component call. |
| `StagedPoint`                 | One staged point: `(position, segment_type, smooth, name)`.                                                                                               |
| `staged_node_kinds(points)`   | Native node kind per staged point: `move`, `on`, `cubic` or `quad`.                                                                                       |
| `FONTGATE_NODE_TYPES`         | FontGate `fgNode` type for each of those kinds.                                                                                                           |
| `invert_transform(transform)` | Inverse of an affine transform; raises `ValueError` if it is singular.                                                                                    |

`FontGatePointPen(target, kind="layer")` or `kind="element"` states the
target kind instead of detecting it from the native type name, for wrappers
and test doubles. `PenError` subclasses `fontTools.pens.basePen.PenError` when
fontTools is installed, so either `except` clause catches it.

Not ported: `DecomposedTransform`, the decomposing filter pens, and the pens
that need a graphics toolkit, cu2qu or a TrueType glyph object.

## Parity with fontTools

`tests/test_parity.py` sends the same scripted drawings to the fontTools class
and to the `fontlab_pens` class, then compares the recordings, bounds and
areas. The drawings cover lines, cubics, super-beziers, multi-off quadratic
strings, off-curve-only (`None`-terminated) TrueType contours, open contours,
components and transforms. The relevant upstream fontTools tests are ported in
`tests/ported/`.

## Development

```sh
./test.sh
```

This runs pytest on Python 3.11 through `uv`. fontTools is installed only for
the tests, and coverage must stay at 80% or above. The test environment must
install this checkout (the command uses `--with-editable`): pytest
`pythonpath = ["src"]` does not reach subprocesses, and isolated Python
(`-I`) also ignores `PYTHONPATH`. Running pytest without that installation
causes seven subprocess import failures; keep their isolation checks intact.

### Build the documentation

ProperDocs builds `src_docs/md/` into `docs/` with the `fly-january-remote`
theme. Use the same hash-locked Python 3.13 dependencies as CI.

```sh
uv venv --python 3.13 .docs-venv
uv pip install --python .docs-venv/bin/python --require-hashes -r src_docs/requirements.txt
PATH="$PWD/.docs-venv/bin:$PATH" sh src_docs/build.sh
.docs-venv/bin/python -m unittest discover -s tests_docs -v
```

### Publish a release

Run `./release.py` from the branch you intend to release. It commits pending changes,
untracked files included, tags the next version, builds it and pushes the branch and the
tag. Every pushed `vX.Y.Z` tag starts `.github/workflows/release.yml`, which builds from
the tag, attaches the files to the GitHub release and uploads the wheel and the source
archive to PyPI through Trusted Publishing. `./publish.py` does the same, then waits for
the workflow and checks PyPI; it needs an authenticated GitHub CLI.

## Licence

Apache-2.0. Ported fontTools code stays under its MIT notice; see `NOTICE`.

The drawing demos edit the open glyph with history. Outline Measurements prints to Output. [Scripts demos](Scripts/README.md)
