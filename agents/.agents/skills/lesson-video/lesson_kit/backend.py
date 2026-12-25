"""Backend diagram pieces: clients, servers, databases, caches, queues, requests.

Adapted from common/components.py in Dhruvjn007/manimate (MIT, see THIRD_PARTY.md),
restyled for this kit. `from lesson_kit.backend import *`
"""
from manim import *

from . import ACCENT, BAD, DIM, INK, OK, PANEL, T, WARM

STROKE = 3
__all__ = ["Client", "Server", "Database", "Cache", "Queue", "connect", "send"]


def _body(shape, color):
    return shape.set_stroke(color, STROKE).set_fill(PANEL, 1)


class Component(VGroup):
    """A drawing (.body) with its name underneath (.name_label)."""

    def __init__(self, body, name):
        self.body = body
        self.name_label = T(name, 24).next_to(body, DOWN, buff=0.2)
        super().__init__(body, self.name_label)


class Client(Component):
    def __init__(self, name="Client", color=ACCENT):
        frame = _body(RoundedRectangle(width=1.5, height=1.05, corner_radius=0.15), color)
        screen = Rectangle(width=1.0, height=0.5).set_stroke(color, 2).set_fill(color, 0.25)
        screen.move_to(frame).shift(UP * 0.1)
        stand = Line(LEFT * 0.2, RIGHT * 0.2).set_stroke(color, 2).next_to(screen, DOWN, buff=0.12)
        super().__init__(VGroup(frame, screen, stand), name)


class Server(Component):
    def __init__(self, name="Server", color=ACCENT):
        box = _body(Rectangle(width=1.4, height=1.7), color)
        racks = VGroup(*(Line(LEFT * 0.45, RIGHT * 0.25).set_stroke(DIM, 2) for _ in range(3)))
        racks.arrange(DOWN, buff=0.32).move_to(box).shift(DOWN * 0.12)
        self.light = Dot(radius=0.08, color=OK).move_to(box.get_corner(UR) + DL * 0.22)
        super().__init__(VGroup(box, racks, self.light), name)

    def status(self, color):
        """Animation: OK is healthy, WARM is busy, BAD is failing."""
        return self.light.animate.set_color(color)


class Database(Component):
    def __init__(self, name="Database", color=ACCENT, width=1.4, height=1.3):
        top = _body(Ellipse(width=width, height=0.36), color).shift(UP * height / 2)
        bottom = _body(Ellipse(width=width, height=0.36), color).shift(DOWN * height / 2)
        # Hides the back half of the bottom rim.
        middle = Rectangle(width=width, height=height, stroke_width=0).set_fill(PANEL, 1)
        sides = VGroup(*(Line(top.get_edge_center(d), bottom.get_edge_center(d)) for d in (LEFT, RIGHT)))
        super().__init__(VGroup(bottom, middle, sides.set_stroke(color, STROKE), top), name)


class Cache(Component):
    def __init__(self, name="Cache", color=WARM):
        self.box = _body(RoundedRectangle(width=1.1, height=1.1, corner_radius=0.14), color)
        bolt = Polygon([.1, .4, 0], [-.2, -.04, 0], [0, -.04, 0], [-.1, -.4, 0], [.2, .08, 0], [0, .08, 0],
                       stroke_width=0, fill_color=INK, fill_opacity=1).move_to(self.box)
        super().__init__(VGroup(self.box, bolt), name)

    def flash(self, hit=True):
        """Animation: green for a hit, red for a miss."""
        return Indicate(self.box, color=OK if hit else BAD, scale_factor=1.1)


class Queue(Component):
    def __init__(self, slots=5, name="Queue", color=ACCENT):
        self.cells = VGroup(*(_body(Square(0.5), color) for _ in range(slots))).arrange(RIGHT, buff=0)
        self.count = 0
        super().__init__(self.cells, name)

    def push(self, color=WARM):
        self.count += 1
        return self.cells[self.count - 1].animate.set_fill(color, 1)

    def pop(self):
        self.count -= 1
        return self.cells[self.count].animate.set_fill(PANEL, 1)


def connect(a, b, color=DIM, both=False):
    """Arrow between two components, edge to edge. both=True gives it two heads."""
    a, b = getattr(a, "body", a), getattr(b, "body", b)
    dx, dy, _ = b.get_center() - a.get_center()
    way = (RIGHT if dx > 0 else LEFT) if abs(dx) >= abs(dy) else (UP if dy > 0 else DOWN)
    kind = DoubleArrow if both else Arrow
    return kind(a.get_edge_center(way), b.get_edge_center(-way), buff=0.15, color=color,
                stroke_width=4, tip_length=0.2)


def send(arrow, color=ACCENT, back=False, run_time=0.9):
    """Animation: a glowing request travels along an arrow, or back along it."""
    path = Line(arrow.get_start(), arrow.get_end())
    if back:
        path.reverse_direction()
    dot = VGroup(*(Dot(radius=r, color=color, fill_opacity=o) for r, o in ((.22, .12), (.15, .25), (.08, 1))))
    dot.check_ok = True
    dot.move_to(path.get_start())
    return Succession(FadeIn(dot, run_time=run_time * 0.1),
                      MoveAlongPath(dot, path, run_time=run_time * 0.8, rate_func=smooth),
                      FadeOut(dot, run_time=run_time * 0.1))
