"""Everything a lesson script needs: `from lesson_kit import *`."""
import json
import os
import re
from contextlib import contextmanager
from pathlib import Path

from manim import *

from . import checks
from .speech import CACHE, Timing, pronounce

WORK = Path(os.environ.get("LESSON_WORK") or CACHE / "work")

BG, PANEL, EDGE = "#0E151B", "#16212A", "#2C3B47"
INK, DIM = "#E8EEF2", "#8A9BA8"
ACCENT, WARM = "#5CC8E0", "#F2AE66"
STRING, OK, BAD = "#A9D99A", "#7BD88F", "#FF8078"
MONO, SANS = "JetBrainsMono Nerd Font", "Adwaita Sans"

config.background_color = BG


def T(text, size=32, color=INK, weight=NORMAL, font=SANS):
    """Text. Pango kerns badly at small sizes, so lay out large and scale down."""
    mob = Text(text, font=font, font_size=96, color=color, weight=weight).scale(size / 96)
    mob.size, mob.src = size, text
    return mob


def level(*mobs):
    """Put labels on one baseline. Centring them does not: "page" hangs lower than "main"."""
    def base(m):
        i = next(i for i, c in enumerate(m.src) if c in "acemnorsuvwxz")
        return (m.glyphs[i] if getattr(m, "is_code", False) else m[i]).get_bottom()[1]
    for m in mobs[1:]:
        m.shift(UP * (base(mobs[0]) - base(m)))


class Code(VGroup):
    """Monospaced text whose characters can be picked out by substring or line."""

    is_code = True
    KEYWORDS = (r"#include|\b(package|import|func|int|return|module|require|var|const|type|struct|"
                r"interface|map|chan|go|defer|if|else|for|range|switch|case|default|break|continue)\b")

    def __init__(self, src, size=24, accent=None, color=INK, keywords=KEYWORDS):
        text = Text(src, font=MONO, font_size=96, color=color,
                    disable_ligatures=True, line_spacing=0.9).scale(size / 96)
        assert len(text) == len(src), "Manim dropped characters: does the text start or end with a space?"
        self.src, self.size = src, size
        self.glyphs = {i: text[i] for i, c in enumerate(src) if not c.isspace()}
        super().__init__(*self.glyphs.values())
        if accent:
            for m in re.finditer(keywords, src):
                self.span(*m.span()).set_color(accent)
            for m in re.finditer(r'"[^"\n]*"|<\w+>', src):
                self.span(*m.span()).set_color(STRING)

    def span(self, start, end):
        return VGroup(*(g for i, g in self.glyphs.items() if start <= i < end))

    def find(self, part, nth=0):
        at = -1
        for _ in range(nth + 1):
            at = self.src.index(part, at + 1)
        return self.span(at, at + len(part))

    def line(self, n):
        lines = self.src.split("\n")
        start = sum(len(l) + 1 for l in lines[:n])
        return self.span(start, start + len(lines[n]))

    def focus(self, *groups):
        """Animation: dim everything except these pieces. No pieces dims it all."""
        keep = {id(g) for group in groups for g in group}
        return AnimationGroup(*(g.animate.set_opacity(1 if id(g) in keep else 0.22) for g in self))

    def unfocus(self):
        return AnimationGroup(*(g.animate.set_opacity(1) for g in self))


def terminal(text, size=30, bad=(), good=(), dim=()):
    """Terminal text with tinted prompts. bad, good and dim are line numbers."""
    code = Code(text, size)
    for n, line in enumerate(text.split("\n")):
        if line.startswith("❯"):
            code.line(n)[0].set_color(ACCENT)
    for lines, tint in ((bad, BAD), (good, OK), (dim, DIM)):
        for n in lines:
            code.line(n).set_color(tint)
    return code


class Panel(VGroup):
    """A titled card. .box, .label and .body can be animated separately."""

    is_panel = True

    def __init__(self, body, title, color=DIM, width=None, height=None):
        self.box = RoundedRectangle(corner_radius=0.14, width=width or body.width + 0.9,
                                    height=height or body.height + 1.25, fill_color=PANEL, fill_opacity=1,
                                    stroke_color=EDGE, stroke_width=2)
        self.label = T(title, 20, color, font=MONO)
        self.label.next_to(self.box.get_corner(UL), DR, buff=0.26)
        self.body = body.next_to(self.box.get_corner(UL), DR, buff=0).shift(RIGHT * 0.42 + DOWN * 0.84)
        super().__init__(self.box, self.label, self.body)


def mark(target, color=ACCENT, buff=0.05):
    """An outline round part of the picture."""
    return SurroundingRectangle(target, color=color, buff=buff, corner_radius=0.06, stroke_width=3)


class Lesson(Scene):
    """One video. Set part, parts, series and name, then write construct()."""

    part, parts, series, name = 1, 1, "", ""
    ALLOW = {}  # {"still": "why it is fine"} silences one kind of check for this video

    def setup(self):
        self.captions, self.issues, self.beats, self.moves = [], [], [], []

    @property
    def now(self):
        return self.renderer.time

    def issue(self, kind, detail):
        if kind not in self.ALLOW and (kind, detail) not in [i[1:] for i in self.issues]:
            self.issues.append((round(self.now, 1), kind, detail))

    def look(self):
        for kind, detail in checks.layout(self):
            self.issue(kind, detail)

    def play(self, *args, **kwargs):
        start = self.now
        super().play(*args, **kwargs)
        if not all(isinstance(a, Wait) for a in args):
            self.moves.append((start, self.now))

    @contextmanager
    def say(self, text, gap=0.35):
        """Speak a line. Inside the block, line.until("phrase") waits for those words."""
        timing = Timing(text)
        start = self.now
        self.add_sound(str(timing.path))
        if timing.missed:
            self.issue("voice", f"may have misread {timing.missed}, heard: {timing.heard}")
        scene = self

        class Line_:
            def until(self, phrase, lead=0.15):
                target = start + timing.at(phrase) - lead
                if scene.now - target > 0.4:
                    scene.issue("late", f"{phrase!r} was said {scene.now - target:.1f}s before its picture")
                if target - scene.now > 1 / config.frame_rate:
                    scene.look()
                    scene.wait(target - scene.now)

        yield Line_()
        self.captions += [(start + a, start + b, s) for a, b, s in timing.sentences()]
        over = self.now - (start + timing.length + gap)
        if over > 0.6:
            self.issue("slow", f"animation outlasts the voice by {over:.1f}s: {text[:40]}")
        self.look()
        if over < -1 / config.frame_rate:
            self.wait(-over)
        self.beats.append((start, self.now))
        edges = [start] + [t for a, b in self.moves if b > start for t in (max(a, start), b)] + [start + timing.length]
        still = max(b - a for a, b in zip(edges[::2], edges[1::2]))
        if still > 6:
            self.issue("still", f"nothing moves for {still:.1f}s: {text[:40]}")

    def tear_down(self):
        WORK.mkdir(parents=True, exist_ok=True)
        (WORK / f"{type(self).__name__}.json").write_text(
            json.dumps({"captions": self.captions, "issues": self.issues, "beats": self.beats}))

    def opening(self, line):
        """Title card, spoken over, that shrinks into the corner."""
        kicker = T(f"{self.series}, part {self.part} of {self.parts}", 26, ACCENT)
        title = T(self.name, 60, weight=BOLD)
        VGroup(kicker, title).arrange(DOWN, aligned_edge=LEFT, buff=0.35).to_edge(LEFT, buff=1.2)
        self.corner = T(self.name, 20, DIM).to_corner(UL, buff=0.4)
        with self.say(line):
            self.play(FadeIn(kicker, shift=UP * 0.15), run_time=0.5)
            self.play(FadeIn(title, shift=UP * 0.2), run_time=0.7)
        self.play(FadeOut(kicker), ReplacementTransform(title, self.corner), run_time=0.7)

    def typing(self, group, seconds=None):
        self.play(ShowIncreasingSubsets(group, rate_func=linear),
                  run_time=seconds or max(0.4, len(group) * 0.045))

    def clear_stage(self, *keep):
        """Fade out everything except the corner title and anything in keep."""
        stay = {id(self.corner), *(id(m) for m in keep)}
        self.play(*(FadeOut(m) for m in self.mobjects if id(m) not in stay), run_time=0.5)
