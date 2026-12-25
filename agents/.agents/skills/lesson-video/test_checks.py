# /// script
# requires-python = ">=3.12,<3.14"
# dependencies = ["manim==0.22.1", "numpy"]
# ///
"""Broken layouts the checks must catch, and good ones they must leave alone.

    uv run test_checks.py
"""
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lesson_kit import *  # noqa: E402
from lesson_kit.backend import Client, Server, connect  # noqa: E402

config.media_dir = tempfile.mkdtemp(prefix="lesson-checks-")  # not the skill folder
CODE = 'import (\n    "fmt"\n    "os"\n)\n\nfunc main() {\n    fmt.Println("Hello, World!")\n}'


def kinds(*mobs):
    return {kind for kind, _ in checks.layout(SimpleNamespace(mobjects=list(mobs)))}


def through(a, b, middle):
    return [a, b, middle, Arrow(a.body.get_right(), b.body.get_left(), buff=0.1)]


code = Code(CODE, 24)
left, right = Client().move_to(LEFT * 5), Server().move_to(RIGHT * 5)
CASES = [
    # Go day 1, first draft: the closing brace fell out of the bottom of its panel.
    ("overflow", [Panel(Code(CODE, 24), "main.go", width=8.6, height=4.4)]),
    ("off-frame", [T("too far right", 40).move_to(RIGHT * 6.5)]),
    ("text-x-text", [T("one label", 40), T("another", 40).shift(RIGHT * 0.5)]),
    ("text-x-line", [code, Line(code.get_corner(DL), code.get_corner(UR))]),
    ("text-hidden", [T("under", 30), Square(3, fill_opacity=1)]),
    ("line-x-shape", through(left, right, Server("Middle"))),
    ("small-text", [T("tiny", 12)]),
    (None, [Panel(Code(CODE, 24), "main.go")]),
    (None, [code, mark(code.find('"os"')), mark(code.find("main"))]),
    (None, [left, right, connect(left, right)]),
    (None, [T("under", 30), Square(3, fill_opacity=1), T("a label on a plate", 20)][1:]),
]
failed = 0
for want, mobs in CASES:
    got = kinds(*mobs)
    good = want in got if want else not got
    failed += not good
    print("ok  " if good else "FAIL", want or "clean", sorted(got))
sys.exit(bool(failed))
