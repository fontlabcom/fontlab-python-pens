# this_file: src/fontlab_pens/stroke.py
"""Validated stroke descriptions and capability-gated writes to FontLab elements.

Variants follow Proteus percentages: proportion and contrast are rounded to two
percentage decimal places, so finer input precision is intentionally not retained.
Native imports are lazy. Plans stage all shapes before touching live layers;
a native commit failure can still leave partial geometry, as with FlPointPen.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from decimal import Decimal
from enum import IntEnum
from types import MappingProxyType
from typing import Any

from fontlab_pens._native import layer_of
from fontlab_pens.base import PenError
from fontlab_pens.fontlab import FlPointPen, draw_points
from fontlab_pens.recording import RecordingPointPen

__all__ = [
    "Cap",
    "CapType",
    "Join",
    "StrokePlan",
    "StrokeStyle",
    "UnsupportedStroke",
    "add_smart_corners",
    "apply_plan",
    "apply_stroke",
    "compatibility",
    "expand_stroke",
    "new_stroke",
    "set_smart_corner_parameters",
    "smart_corner_parameters",
]

_ISSUE = "https://github.com/Fontlab/fl/issues/8626"
# Smart corners Python API issue: SmartCornerParameters lacked inktrap_len before
# 9.1.9813, and builds before 9813 have no flShape.addSmartCorner(s) binding either.
_SMART_CORNER_ISSUE = "https://github.com/Fontlab/fl/issues/8628"
_CORNER_FIELDS = ("curvature", "inktrap_len")
_CURVATURE_RANGE = (0.0, 1.0)  # package policy: FontLab 9.1.9813 stores any value


class CapType(IntEnum):
    """FontGate cap kinds, using their native numeric values."""

    BUTT = 0
    SQUARE = 1
    ROUND = 2
    HORIZONTAL = 3
    VERTICAL = 4
    FIXED = 5


class Join(IntEnum):
    """Proteus join kinds, independent of Qt's enum values."""

    BEVEL = 0
    ROUND = 1
    MITER = 2


def _finite(value: Any, field: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(f"{field} must be a finite float") from error
    if not math.isfinite(result):
        raise ValueError(f"{field} must be a finite float")
    return result


def _enum(value: Any, enum: type[IntEnum], field: str) -> IntEnum:
    try:
        return enum(value)
    except (ValueError, TypeError) as error:
        raise ValueError(f"{field} must be a valid {enum.__name__}") from error


@dataclass(frozen=True)
class Cap:
    """One immutable cap, with offsets/shaping/curvature in fractional units."""

    type: CapType = CapType.BUTT
    offset: float = 0.0
    shaping: float = 0.0
    rotation: float = 0.0
    curvature: float = 0.554

    def __post_init__(self) -> None:
        object.__setattr__(self, "type", _enum(self.type, CapType, "type"))
        for name in ("offset", "shaping", "rotation", "curvature"):
            object.__setattr__(self, name, _finite(getattr(self, name), name))


@dataclass(frozen=True)
class StrokeStyle:
    """A stroke in design units, independent of installed native capabilities."""

    thickness: float
    proportion: float = 0.5
    contrast: float = 1.0
    rotation: float = 0.0
    join: Join = Join.MITER
    miter_limit: float = 3.0
    remove_overlap: bool = False
    cap0: Cap = Cap()
    cap1: Cap = Cap()

    def __post_init__(self) -> None:
        for name in ("thickness", "proportion", "contrast", "rotation", "miter_limit"):
            object.__setattr__(self, name, _finite(getattr(self, name), name))
        if self.thickness < 0:
            raise ValueError("thickness must be >= 0")
        if not 0 <= self.proportion <= 1:
            raise ValueError("proportion must be between 0 and 1 inclusive")
        if self.contrast < 0:
            raise ValueError("contrast must be >= 0")
        if self.miter_limit <= 0:
            raise ValueError("miter_limit must be > 0")
        object.__setattr__(self, "join", _enum(self.join, Join, "join"))
        if not isinstance(self.remove_overlap, bool):
            raise ValueError("remove_overlap must be a bool")  # noqa: TRY004 - validation contract
        if not isinstance(self.cap0, Cap) or not isinstance(self.cap1, Cap):
            raise ValueError("cap0 and cap1 must be Cap values")  # noqa: TRY004 - validation contract

    def to_variant(self) -> dict[str, Any]:
        """Return Proteus keys with defaults omitted and percentages scaled."""
        result = {}
        for name, default in (("proportion", 50), ("contrast", 100)):
            value = _finite(round(getattr(self, name) * 100, 2), name)
            if value != default:
                result[name] = value
        for name, default in (("rotation", 0), ("thickness", 0), ("miter_limit", 3.0)):
            if (value := getattr(self, name)) != default:
                result[name] = value
        if self.remove_overlap:
            result["remove_overlap"] = True
        if self.join != Join.MITER:
            result["join"] = self.join.name.lower()
        for index, cap in enumerate((self.cap0, self.cap1)):
            if cap.type != CapType.BUTT:
                result[f"cap{index}"] = cap.type.name.lower()
            for name, default in (("offset", 0), ("shaping", 0), ("curvature", 0.554)):
                if (value := getattr(cap, name)) != default:
                    result[f"cap_{name}{index}"] = _finite(
                        Decimal(str(value)) * 100, f"cap_{name}{index}"
                    )
            if cap.rotation:
                result[f"cap_rotation{index}"] = cap.rotation
        return result

    @classmethod
    def from_variant(cls, d: Mapping[str, Any]) -> StrokeStyle:
        """Read Proteus keys; thickness takes precedence over its width alias."""
        if not isinstance(d, Mapping):
            raise ValueError("stroke variant must be a mapping")  # noqa: TRY004 - validation contract
        values = dict(d)
        width = values.pop("width", 0.0)
        kwargs = {"thickness": values.pop("thickness", width)}
        for name, default in (("proportion", 50), ("contrast", 100)):
            kwargs[name] = float(Decimal(str(_finite(values.pop(name, default), name))) / 100)
        for name, default in (("rotation", 0), ("miter_limit", 3), ("remove_overlap", False)):
            kwargs[name] = values.pop(name, default)
        kwargs["join"] = _variant_enum(values.pop("join", "miter"), Join, "join")
        for index in range(2):
            cap = {"type": _variant_enum(values.pop(f"cap{index}", "butt"), CapType, f"cap{index}")}
            for name, default in (("offset", 0), ("shaping", 0), ("curvature", 55.4)):
                key = f"cap_{name}{index}"
                cap[name] = float(Decimal(str(_finite(values.pop(key, default), key))) / 100)
            cap["rotation"] = values.pop(f"cap_rotation{index}", 0)
            kwargs[f"cap{index}"] = Cap(**cap)
        if values:
            raise ValueError(f"Unknown stroke variant keys: {', '.join(map(str, values))}")
        return cls(**kwargs)

    def with_(self, **changes: Any) -> StrokeStyle:
        """Return a validated copy with the requested fields replaced."""
        return replace(self, **changes)


def _variant_enum(value: Any, enum: type[IntEnum], field: str) -> IntEnum:
    names = {member.name.lower(): member for member in enum}
    if not isinstance(value, str) or value not in names:
        raise ValueError(f"{field} must be one of {', '.join(names)}")
    return names[value]


class UnsupportedStroke(PenError):
    """Requested fields need a native API that this FontLab host lacks."""

    def __init__(self, fields: Iterable[str], issue: str = _ISSUE) -> None:
        self.fields = tuple(fields)
        self.issue = issue
        super().__init__(f"Unsupported stroke fields: {', '.join(self.fields)}; see {issue}")


def _load_native() -> Any:
    from PythonQt.QtCore import Qt
    from PythonQt.QtGui import QPen

    from fontlab_pens.fontlab import _load_native as load_geometry

    native = load_geometry()
    native.QPen = QPen
    native.Qt = Qt
    return native


_VARIANT_FIELD = {
    **{f"cap{i}": f"cap{i}" for i in (0, 1)},
    **{
        f"cap_{n}{i}": f"cap{i}"
        for n in ("offset", "shaping", "curvature", "rotation")
        for i in (0, 1)
    },
}


def _shape(shape: Any) -> None:
    if type(shape).__name__ != "flShape":
        raise TypeError(
            f"Expected flShape element, got {type(shape).__name__}; pass layer.shapes[i]"
        )


def apply_stroke(shape: Any, style: StrokeStyle, *, native: Any = None) -> None:
    """Apply supported fields, refusing unsupported values before any shape write.

    This writes no history and sends no notification: use it on detached elements,
    or wrap a live element's edit in the layer's history step (as apply_plan does).

    FontLab ignores ``setPen`` on varicolored shapes, so their QPen stays unchanged.
    """
    _shape(shape)
    if not isinstance(style, StrokeStyle):
        raise TypeError("style must be a StrokeStyle")
    parameters = "penParameters" in dir(type(shape))
    variant = style.to_variant()
    if not parameters:
        # Compare scaled variant keys, so values to_variant treats as default pass.
        fields = tuple(
            dict.fromkeys(
                _VARIANT_FIELD.get(key, key)
                for key in variant
                if key not in ("thickness", "join", "miter_limit")
            )
        )
        if fields:
            raise UnsupportedStroke(fields)
    else:
        # The native setter starts from the shape's old QPen and overrides only the
        # keys sent, so send every pen-derived field explicitly. The integer join is
        # also safe on builds whose join_code inverts name comparison (fl#8630).
        variant["thickness"] = style.thickness
        variant["join"] = int(style.join)
        variant["miter_limit"] = style.miter_limit
        variant.setdefault("cap0", style.cap0.type.name.lower())
        variant.setdefault("cap1", style.cap1.type.name.lower())
    native = _load_native() if native is None else native
    pen = native.QPen(shape.pen)
    pen.setWidthF(style.thickness)
    # A fresh flShape has Qt.NoPen; FontLab exports thickness 0 for it. Thickness 0
    # means no stroke, not Qt's cosmetic one-pixel pen.
    if style.thickness == 0:
        pen.setStyle(native.Qt.NoPen)
    elif pen.style() == native.Qt.NoPen:
        pen.setStyle(native.Qt.SolidLine)
    pen.setJoinStyle(
        {
            Join.MITER: native.Qt.MiterJoin,
            Join.ROUND: native.Qt.RoundJoin,
            Join.BEVEL: native.Qt.BevelJoin,
        }[style.join]
    )
    pen.setMiterLimit(style.miter_limit)
    # The native setter validates and may raise; run it before the QPen write so a
    # refusal leaves the shape unchanged.
    if parameters:
        shape.penParameters = variant
    shape.pen = pen


def expand_stroke(shape: Any) -> None:
    """Expand an element only when the host exposes the native operation."""
    _shape(shape)
    if "expandStroke" not in dir(type(shape)):
        raise UnsupportedStroke(("expand",))
    if shape.expandStroke() is False:
        raise PenError("FontLab could not expand the stroke (no pen or failed makeStroke)")


def new_stroke(
    style: StrokeStyle, drawing: Any, *, expand: bool = False, native: Any = None
) -> Any:
    """Create a detached stroked ``flShape`` from nothing but points and a style.

    ``drawing`` is a ``RecordingPointPen`` (or its ``value``) to replay, or a
    callable that receives a point pen and draws the centerline. The element is
    not attached to any layer: add it with ``layer.addShape(shape)`` inside the
    layer's history step. Hosts without ``flShape.penParameters`` accept only
    thickness, join and miter limit (see fl#8626). ``expand=True`` outlines the
    stroke before returning it.
    """
    if not isinstance(style, StrokeStyle):
        raise TypeError("style must be a StrokeStyle")
    if isinstance(drawing, RecordingPointPen):
        replay = drawing.replay
    elif callable(drawing):
        replay = drawing
    else:
        recording = RecordingPointPen()
        recording.value.extend(drawing)
        replay = recording.replay
    native = _load_native() if native is None else native
    shape = native.flShape()
    with FlPointPen(shape, native=native) as pen:
        replay(pen)
    apply_stroke(shape, style, native=native)
    if expand:
        expand_stroke(shape)
    return shape


def add_smart_corners(
    shape: Any, radius: float = 20.0, *, smooth: bool = False, nodes: Iterable[Any] | None = None
) -> int:
    """Add FontLab smart corners to an element and return how many were added.

    With ``nodes`` (``flNode`` objects of ``shape``), only those corners get one;
    otherwise every eligible corner does. A negative radius makes an ink trap.
    The first corner on a plain outline makes FontLab move a copy of the
    contours into a Smart Corners source, so the given nodes go stale; each
    node is therefore found again by contour and node index in
    ``shape.smartCornerSource()``. Node objects are invalid afterwards:
    reacquire them from the shape. Wrap a live element's edit in the layer's
    history step. Needs the native ``flShape.addSmartCorners`` binding
    (FontLab 9.1.9813 and later); older hosts raise ``UnsupportedStroke``.
    """
    _shape(shape)
    radius = _finite(radius, "radius")
    if nodes is None:
        if "addSmartCorners" not in dir(type(shape)):
            raise UnsupportedStroke(("smart_corners",), _SMART_CORNER_ISSUE)
        return int(shape.addSmartCorners(radius, bool(smooth)) or 0)
    if "addSmartCorner" not in dir(type(shape)):
        raise UnsupportedStroke(("smart_corner",), _SMART_CORNER_ISSUE)
    count = 0
    for where in [_node_position(shape, node) for node in nodes]:
        node = _source_node(shape, where)
        if node is not None and shape.addSmartCorner(node, radius, bool(smooth)) is True:
            count += 1
    return count


def _load_font_types() -> Any:
    """Return the ``fontlab`` module inside FontLab, or None outside it."""
    try:
        import fontlab
    except ImportError:
        return None
    return fontlab


def _package(font: Any, native: Any = None) -> Any:
    """Return the ``flPackage`` for ``font`` (an ``flPackage`` or an ``fgFont``).

    Inside FontLab the check is ``isinstance(font, fontlab.flPackage)``, and an
    ``fgFont`` such as ``fl.CurrentFont()`` is wrapped with ``flPackage(font)``
    (one argument, proven in Proteus ``pyflPackageImpl`` and live in 9.1.9813: it
    resolves to the same open font). Without the native module only the class
    names are compared. A host whose package lacks ``smartCornerParameters``
    raises ``UnsupportedStroke``.
    """
    native = _load_font_types() if native is None else native
    kind = type(font).__name__
    if native is not None and isinstance(font, native.flPackage):
        package = font
    elif native is not None and kind == "fgFont":
        package = native.flPackage(font)
    elif native is None and kind == "flPackage":
        package = font
    else:
        raise TypeError(f"Expected flPackage or fgFont, got {kind}")
    if "smartCornerParameters" not in dir(type(package)):
        raise UnsupportedStroke(("smart_corner_parameters",), _SMART_CORNER_ISSUE)
    return package


def _read_corners(package: Any) -> dict[str, float]:
    value = package.smartCornerParameters
    if not all(hasattr(value, field) for field in _CORNER_FIELDS):
        raise UnsupportedStroke(_CORNER_FIELDS, _SMART_CORNER_ISSUE)
    return {field: float(getattr(value, field)) for field in _CORNER_FIELDS}


def _corner_value(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{field} must be a number, got {type(value).__name__}")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{field} must be a finite number")
    if field == "curvature" and not _CURVATURE_RANGE[0] <= result <= _CURVATURE_RANGE[1]:
        raise ValueError(f"curvature must be between 0 and 1, got {result}")
    if field == "inktrap_len" and result < 0:
        raise ValueError(f"inktrap_len must not be negative, got {result}")
    return result


def smart_corner_parameters(font: Any, *, native: Any = None) -> dict[str, float]:
    """Return the font's smart-corner defaults: ``curvature`` and ``inktrap_len``.

    ``font`` is an ``flPackage`` or an ``fgFont`` (``fl.CurrentFont()``). Reads
    ``flPackage.smartCornerParameters``. Hosts whose structure lacks
    ``inktrap_len`` (before FontLab 9.1.9813) raise ``UnsupportedStroke``.
    ``native`` is the ``fontlab`` module or a namespace with ``flPackage``
    (imported from FontLab when omitted); outside FontLab only the class names
    are checked.
    """
    return _read_corners(_package(font, native))


def set_smart_corner_parameters(
    font: Any,
    *,
    curvature: float | None = None,
    inktrap_len: float | None = None,
    native: Any = None,
) -> dict[str, float]:
    """Set the font's smart-corner defaults and return the values FontLab stored.

    ``font`` is an ``flPackage`` or an ``fgFont``. Omitted fields keep their
    value; a call with neither field writes nothing. ``curvature`` must be within
    0..1 and ``inktrap_len`` must not be negative (FontLab itself stores any
    value). Bools and non-numbers raise ``TypeError``, non-finite or out-of-range
    numbers ``ValueError``, all before any write. If FontLab stores a different
    value, the setter attempts to restore both defaults and raises ``PenError``.
    The error reports if restoration fails.

    ``native`` is the ``fontlab`` module or a namespace with ``flPackage``
    (imported from FontLab when omitted), as for the pens.

    FontLab stores the values on the key master and rebuilds smart corners on the
    key layer only; existing corners keep the values saved in their own builder.
    The change makes no Undo step. Verified in FontLab 9.1.9813, including VFJ
    save and reopen.
    """
    package = _package(font, native)
    current = _read_corners(package)
    request = {
        field: _corner_value(value, field)
        for field, value in (("curvature", curvature), ("inktrap_len", inktrap_len))
        if value is not None
    }
    if not request:
        return current
    expected = {**current, **request}
    package.smartCornerParameters = expected  # the binding accepts a dict
    stored = _read_corners(package)
    wrong = {
        f: stored[f] for f, v in expected.items() if not math.isclose(stored[f], v, abs_tol=1e-6)
    }
    if wrong:
        detail = ", ".join(f"{f} {expected[f]} -> {v}" for f, v in wrong.items())
        message = f"FontLab stored other smart-corner values: {detail}"
        try:
            package.smartCornerParameters = current
            restored = _read_corners(package)
        except Exception as error:
            raise PenError(f"{message}. Could not restore previous values") from error
        if any(not math.isclose(restored[f], v, abs_tol=1e-6) for f, v in current.items()):
            raise PenError(f"{message}. Failed to restore previous values: {restored}")
        raise PenError(message)
    return stored


def _node_position(shape: Any, node: Any) -> tuple[int, int] | None:
    """Return (contour index, node index) of ``node`` in the shape's corner source."""
    source = shape.smartCornerSource()
    contour_id = node.contour.id
    for index, contour in enumerate(source.contours if source is not None else ()):
        if contour.id == contour_id:
            return index, int(node.index)
    return None


def _source_node(shape: Any, where: tuple[int, int] | None) -> Any:
    """Return the current source node at ``where``, or None when it is gone."""
    source = shape.smartCornerSource() if where is not None else None
    if source is None:
        return None
    contour_index, node_index = where
    contours = source.contours
    if contour_index >= len(contours):
        return None
    found = contours[contour_index].nodes()
    return found[node_index] if node_index < len(found) else None


@dataclass(frozen=True)
class StrokePlan:
    """An immutable, ordered mapping from layer names to validated styles."""

    styles: Mapping[str, StrokeStyle]

    def __post_init__(self) -> None:
        if not isinstance(self.styles, Mapping) or not self.styles:
            raise ValueError("styles must be a non-empty mapping")
        for name, style in self.styles.items():
            if not isinstance(name, str) or not name:
                raise ValueError("master names must be non-empty strings")
            if not isinstance(style, StrokeStyle):
                raise ValueError("each master style must be a StrokeStyle")  # noqa: TRY004 - validation contract
        object.__setattr__(self, "styles", MappingProxyType(dict(self.styles)))


def _open_recording(layer: Any) -> tuple[RecordingPointPen, int]:
    recording = RecordingPointPen()
    draw_points(layer, recording)
    result = RecordingPointPen()
    contour = []
    count = 0
    for entry in recording.value:
        op, _, _ = entry
        if op == "beginPath":
            contour = [entry]
        elif op == "addPoint":
            contour.append(entry)
        elif op == "endPath" and len(contour) > 1:
            if contour[1][1][1] == "move":
                result.value.extend([*contour, entry])
                count += 1
            contour = []
    return result, count


def apply_plan(
    glyph: Any,
    plan: StrokePlan,
    *,
    source: str,
    notify: str | None = "Apply stroke plan",
    native: Any = None,
    expand: bool = False,
) -> dict[str, int]:
    """Copy source open contours into one stroked element per named target layer.

    All resolution and detached preparation precede live writes. History is
    initialized before committing, and one notification finalizes attempted
    writes even on failure. Native commits are not atomic; do not blindly retry.
    """
    if type(glyph).__name__ != "flGlyph":
        raise TypeError(f"Expected flGlyph, got {type(glyph).__name__}")
    if not isinstance(plan, StrokePlan):
        raise TypeError("plan must be a StrokePlan")
    source_layer = layer_of(glyph, source)
    layers = [layer_of(glyph, name) for name in plan.styles]
    for layer in layers:
        if layer.autoLayer:
            raise PenError("Cannot write into an automatic flLayer")
        if layer.glyph is None:
            raise PenError("Target flLayer must be attached to an flGlyph")
    recording, count = _open_recording(source_layer)
    if not count:
        raise ValueError(f"Source layer {source!r} has no open contours")
    native = _load_native() if native is None else native
    shapes = []
    for style in plan.styles.values():
        shape = native.flShape()
        with FlPointPen(shape, native=native) as pen:
            recording.replay(pen)
        apply_stroke(shape, style, native=native)
        if expand:
            expand_stroke(shape)
        shapes.append(shape)
    items = [*layers, glyph]
    if notify:
        for item in items:
            item.checkInitHistoryState(0)
    try:
        for layer, shape in zip(layers, shapes, strict=True):
            layer.addShape(shape)
    except BaseException as error:
        if notify:
            try:
                native.flItems.notifyChangesApplied(notify, items)
            except BaseException as notify_error:
                raise error from notify_error
        raise
    if notify:
        native.flItems.notifyChangesApplied(notify, items)
    return dict.fromkeys(plan.styles, count)


def compatibility(layers_or_recordings: Iterable[Any]) -> list[str]:
    """Compare contour point counts/types; positions, metadata and components are ignored.

    Inputs may be flLayer/flShape objects, RecordingPointPen objects, or their
    raw value iterables. This performs no native mutations or native imports.
    """
    signatures = []
    for item in layers_or_recordings:
        if type(item).__name__ in ("flLayer", "flShape"):
            recording = RecordingPointPen()
            draw_points(item, recording)
            value = recording.value
        elif isinstance(item, RecordingPointPen):
            value = item.value
        else:
            value = item
        contours = []
        for op, args, kwargs in value:
            if op == "beginPath":
                contours.append([])
            elif op == "addPoint":
                contours[-1].append(args[1] if len(args) > 1 else kwargs.get("segmentType"))
        signatures.append(contours)
    messages = []
    for index, contours in enumerate(signatures[1:], 1):
        reference = signatures[0]
        if len(contours) != len(reference):
            messages.append(f"Recording {index}: contour count {len(contours)} != {len(reference)}")
        for number, (actual, expected) in enumerate(zip(contours, reference), 1):
            if len(actual) != len(expected):
                messages.append(
                    f"Recording {index}, contour {number}: point count {len(actual)} != {len(expected)}"
                )
            elif actual != expected:
                messages.append(f"Recording {index}, contour {number}: segment types differ")
    return messages
