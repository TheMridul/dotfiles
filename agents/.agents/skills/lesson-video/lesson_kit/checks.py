"""Layout checks, run on the settled picture at every cue and at the end of every line.

The approach, and parts of the geometry, come from qa.py in
badorcas/video-explainer-skills (MIT, see THIRD_PARTY.md).

  off-frame    text or a shape leaves the frame
  overflow     a panel's content spills out of its box
  text-x-text  two labels overlap
  text-x-line  a line, arrow or outline cuts through a character
  text-hidden  an opaque shape covers a label
  line-x-shape an arrow or line runs across a filled shape
  small-text   text too small to read on a phone

Set `mob.check_ok = True` on something that is meant to break a rule.
"""
import numpy as np
from manim import Line, Text, VMobject, config

MIN_SIZE = 18


def _opacity(get):
    try:
        return float(get())
    except Exception:
        return 0.0


def _fill(m):
    return _opacity(m.get_fill_opacity)


def _stroked(m):
    return _opacity(m.get_stroke_width) > 0.3 and _opacity(m.get_stroke_opacity) > 0.15


def _box(m):
    p = m.points if len(m.points) else m.get_all_points()
    return p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()


def _union(boxes):
    b = np.array(boxes)
    return b[:, 0].min(), b[:, 1].max(), b[:, 2].min(), b[:, 3].max()


def _hit(a, b, pad=0.0):
    return a[0] < b[1] - pad and b[0] < a[1] - pad and a[2] < b[3] - pad and b[2] < a[3] - pad


def _within(inner, outer, pad=0.0):
    return (inner[0] >= outer[0] - pad and inner[1] <= outer[1] + pad
            and inner[2] >= outer[2] - pad and inner[3] <= outer[3] + pad)


def _trace(m, step=0.03):
    """Points along the outline, close enough together that no letter slips between them."""
    n = len(m.points) // 4
    if not n:
        return np.zeros((0, 3))
    out = []
    for a, b, c, d in m.points[:n * 4].reshape(n, 4, 3):
        t = np.linspace(0, 1, int(np.clip(np.linalg.norm(d - a) / step, 3, 500)))[:, None]
        out.append((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d)
    return np.concatenate(out)


def _inside(points, box, pad=0.0):
    return ((points[:, 0] > box[0] + pad) & (points[:, 0] < box[1] - pad)
            & (points[:, 1] > box[2] + pad) & (points[:, 1] < box[3] - pad))


def _closed(m):
    return len(m.points) >= 8 and np.linalg.norm(m.points[0] - m.points[-1]) < 1e-3


class Label:
    def __init__(self, name, owner, glyphs, order, size):
        self.name, self.owner, self.size = name, owner, size
        self.glyphs = [_box(g) for g in glyphs]
        self.box = _union(self.glyphs)
        self.order = max(order[id(g)] for g in glyphs)


def _collect(scene):
    family = [f for m in scene.mobjects for f in m.get_family()]
    order = {id(m): i for i, m in enumerate(family)}
    labels, shapes, panels = [], [], []

    def add_label(name, owner, glyphs, size):
        glyphs = [g for g in glyphs if len(g.points) and _fill(g) > 0.15]
        if glyphs:
            labels.append(Label(name.strip()[:28], owner, glyphs, order, size))

    def walk(m):
        if getattr(m, "check_ok", False):
            return
        if getattr(m, "is_code", False):
            for n, line in enumerate(m.src.split("\n")):
                add_label(line, id(m), list(m.line(n)), m.size)
            return
        if isinstance(m, Text):
            add_label(m.text, id(m), list(m), getattr(m, "size", 99))
            return
        if getattr(m, "is_panel", False):
            panels.append(m)
        if isinstance(m, VMobject) and len(m.points) >= 4 and (_stroked(m) or _fill(m) > 0.15):
            shapes.append(m)
        for s in m.submobjects:
            walk(s)

    for m in scene.mobjects:
        walk(m)
    return labels, shapes, panels, order


def layout(scene):
    labels, shapes, panels, order = _collect(scene)
    w, h = config.frame_width / 2, config.frame_height / 2
    frame, safe = (-w, w, -h, h), (-w + 0.25, w - 0.25, -h + 0.25, h - 0.25)
    traces = {id(s): _trace(s) for s in shapes}
    boxes = {id(s): _box(s) for s in shapes}
    plates = [s for s in shapes if _fill(s) >= 0.95 and _closed(s)]
    kind = lambda s: type(s).__name__
    found = set()

    def hidden(box, low, high):
        """Something opaque sits between draw positions low and high, over all of box."""
        return any(low < order[id(p)] < high and _within(box, boxes[id(p)]) for p in plates)

    for s in shapes:
        if not _within(boxes[id(s)], frame, 0.02):
            found.add(("off-frame", kind(s)))
    for p in panels:
        body = [f for f in p.body.get_family() if len(f.points) and _fill(f) > 0.15]
        if body and _fill(p.box) > 0.15 and not _within(_union([_box(f) for f in body]), _box(p.box), -0.12):
            found.add(("overflow", f"panel {p.label.text!r}"))
    for i, a in enumerate(labels):
        if not _within(a.box, safe):
            found.add(("off-frame", repr(a.name)))
        if a.size < MIN_SIZE:
            found.add(("small-text", f"{a.name!r} at {a.size}"))
        for b in labels[i + 1:]:
            if a.owner != b.owner and _hit(a.box, b.box, 0.02) and \
                    not hidden(a.box, a.order, b.order) and not hidden(b.box, b.order, a.order):
                found.add(("text-x-text", f"{a.name!r} / {b.name!r}"))
        for s in shapes:
            if not _hit(a.box, boxes[id(s)]):
                continue
            z = order[id(s)]
            if _stroked(s) and not hidden(a.box, z, a.order):
                near = traces[id(s)][_inside(traces[id(s)], a.box)]
                if len(near) and any(_inside(near, g, 0.012).any() for g in a.glyphs):
                    found.add(("text-x-line", f"{a.name!r} x {kind(s)}"))
            if _fill(s) >= 0.9 and _closed(s) and z > a.order and any(_within(g, boxes[id(s)]) for g in a.glyphs):
                found.add(("text-hidden", f"{a.name!r} under {kind(s)}"))
    for line in (s for s in shapes if isinstance(s, Line)):
        points = traces[id(line)]
        for s in plates:
            box = boxes[id(s)]
            if order[id(line)] < order[id(s)] or box[1] - box[0] < 0.3 or box[3] - box[2] < 0.3:
                continue
            inside = _inside(points, box, 0.06)
            if inside.any() and not inside.all() and inside.sum() * 0.03 > 0.12:
                found.add(("line-x-shape", f"{kind(line)} across {kind(s)}"))
    return sorted(found)
