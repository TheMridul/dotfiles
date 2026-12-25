# /// script
# requires-python = ">=3.12,<3.14"
# dependencies = ["manim==0.22.1", "faster-whisper>=1.1", "numpy"]
# ///
"""Turn a lesson script into narrated videos.

    uv run build.py lesson.py               every scene, 1080p, into ./lesson/
    uv run build.py lesson.py Intro --draft one scene, 480p, into the cache
    uv run build.py lesson.py --out DIR     somewhere else

Exits 1 if any check found a problem. The report names contact sheets to look at.
"""
import argparse
import ast
import hashlib
import importlib.util
import inspect
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
args.add_argument("script", type=Path)
args.add_argument("scenes", nargs="*")
args.add_argument("--draft", action="store_true")
args.add_argument("--out", type=Path)
args = args.parse_args()
script = args.script.resolve()

from lesson_kit import Lesson, speech  # noqa: E402

WORK = speech.CACHE / f"{script.stem}-{hashlib.sha256(str(script).encode()).hexdigest()[:8]}"
WORK.mkdir(parents=True, exist_ok=True)
OUT = args.out.resolve() if args.out else WORK / "draft" if args.draft else script.with_suffix("")


def load():
    spec = importlib.util.spec_from_file_location(script.stem, script)
    module = importlib.util.module_from_spec(spec)
    sys.modules[script.stem] = module
    spec.loader.exec_module(module)
    scenes = [c for _, c in inspect.getmembers(module, inspect.isclass)
              if issubclass(c, Lesson) and "construct" in vars(c) and c.__module__ == script.stem]
    unknown = set(args.scenes) - {c.__name__ for c in scenes}
    if unknown or not scenes:
        sys.exit(f"No such scene: {sorted(unknown)}. Found: {[c.__name__ for c in scenes]}")
    return [c for c in scenes if not args.scenes or c.__name__ in args.scenes]


def narration(names):
    """The text of every say() and opening() in the chosen scenes."""
    lines = []
    for cls in ast.parse(script.read_text()).body:
        if not (isinstance(cls, ast.ClassDef) and cls.name in names):
            continue
        for node in ast.walk(cls):
            if isinstance(node, ast.Call) and getattr(node.func, "attr", "") in ("say", "opening"):
                if not (node.args and isinstance(node.args[0], ast.Constant)):
                    sys.exit(f"{script}:{node.lineno}: narration must be a plain string, so it can be voiced first")
                lines.append(node.args[0].value)
    return list(dict.fromkeys(lines))


def voice(lines):
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(speech.synthesise, lines))
    todo = [t for t in lines if not speech.clip(t).with_suffix(".json").exists()]
    if todo:
        import logging
        from faster_whisper import WhisperModel
        logging.disable(logging.INFO)
        model = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=4, num_workers=3)
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(lambda t: speech.align(t, model), todo))


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def sheet(video, times, name):
    """Tile the frames at these times into one picture, in order."""
    frames = sorted({int(t * 30) for t in times})
    pick = "+".join(f"eq(n\\,{n})" for n in frames)
    path = WORK / f"{name}.png"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vf",
                    f"select='{pick}',scale=480:-1,tile=4x{-(-len(frames) // 4)}:padding=6:color=white",
                    "-frames:v", "1", path], check=True)
    return path


def render(scene):
    name, log = scene.__name__, WORK / f"{scene.__name__}.log"
    # Not shared: Manim deletes its text SVGs as it goes, under other renders' feet.
    media = WORK / "media" / name
    env = os.environ | {"LESSON_WORK": str(WORK), "PYTHONPATH": str(HERE), "PYTHONDONTWRITEBYTECODE": "1"}
    # With caching on, a cache hit advances the clock by the nominal run time
    # instead of the frames written, and the picture drifts from the voice.
    with log.open("w") as f:
        done = subprocess.run([sys.executable, "-W", "ignore", "-m", "manim", "render",
                               "-ql" if args.draft else "-qh", "--fps", "30", "--disable_caching",
                               "--media_dir", media, "-o", name, script, name],
                              stdout=f, stderr=subprocess.STDOUT, cwd=WORK, env=env)
    if done.returncode:
        return f"{name} FAILED, full log in {log}\n{log.read_text()[-2500:]}", True
    raw = max((media / "videos").glob(f"**/{name}.mp4"), key=lambda p: p.stat().st_mtime)
    data = json.loads((WORK / f"{name}.json").read_text())
    srt = WORK / f"{name}.srt"
    srt.write_text("\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for i, (a, b, t) in enumerate(data["captions"], 1)))
    slug = re.sub(r"[^a-z0-9]+", "-", scene.name.lower()).strip("-")
    final = OUT / f"{scene.part}-{slug}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", srt, "-map", "0:v", "-map", "0:a",
                    "-map", "1", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:a", "aac",
                    "-b:a", "160k", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
                    "-movflags", "+faststart", final], check=True)
    settled = sheet(final, [b - 0.1 for _, b in data["beats"]], f"{name}-settled")
    moving = sheet(final, [a + 0.6 for a, _ in data["beats"]], f"{name}-moving")
    issues = [f"  {t:6.1f}s  {kind}: {detail}" for t, kind, detail in data["issues"]]
    return "\n".join([f"{final}", f"  look at {settled}", f"  look at {moving}", *(issues or ["  checks: clean"])]), bool(issues)


def main():
    start = time.time()
    scenes = load()
    lines = narration({c.__name__ for c in scenes})
    voice(lines)
    print(f"{len(lines)} lines voiced and timed ({time.time() - start:.0f}s)", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(render, scenes))
    print(*(text for text, _ in results), sep="\n")
    print(f"done in {time.time() - start:.0f}s")
    sys.exit(any(bad for _, bad in results))


main()
