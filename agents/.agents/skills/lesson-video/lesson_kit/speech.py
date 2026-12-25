"""Narration: how words are said, the voice clips, and when each word is spoken."""
import hashlib
import json
import os
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

CACHE = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "lesson-video"
# Each engine is a command that reads text on stdin and writes raw 24 kHz mono
# s16 to stdout, the variable that names its voice, and anything else it needs.
PHONON = Path(__file__).resolve().parent.parent / "phonon-say"
ENGINES = {
    "phonon": (PHONON, "PHONON_VOICE", {"PHONON_MODEL": "31m-en"}),
    "phonon40": (PHONON, "PHONON_VOICE", {"PHONON_MODEL": "40m-en"}),
    "phonon-hi": (PHONON, "PHONON_VOICE", {"PHONON_MODEL": "40m-hi"}),
    "kokoro": (Path.home() / ".local/bin/kokoro-say", "KOKORO_VOICE", {}),
}
VOICE = os.environ.get("LESSON_VOICE", "phonon:Zoey")
HINDI_VOICE = os.environ.get("LESSON_HINDI_VOICE", "phonon-hi:Rahul")
HINDI = "\u0900-\u0963\u0966-\u097f"  # Devanagari letters, without the danda
RATE, PAUSE = 24000, 0.25  # seconds of silence where the language changes

# Things spelled for the eye, and how the voice should read them. A lesson adds
# its own with pronounce(). Earlier entries win, so put longer ones first.
SPOKEN = [
    ("vcpkg.json", "V C package dot jason"), (".json", " dot jason"),
    ("std::cout", "C out"), ("iostream", "I O stream"),
    ("g++", "G plus plus"), ("C++", "C plus plus"), (":=", "colon equals"),
]
DIGITS = "zero one two three four five six seven eight nine".split()


def pronounce(*pairs):
    """pronounce(("go.mod", "go dot mod"), ...) at the top of a lesson script."""
    SPOKEN[:0] = pairs


def spoken(text):
    for written, said in SPOKEN:
        text = text.replace(written, said)
    return text


def letters(text):
    """Reduce text to bare letters, so "G++" and "G plus plus" compare equal.

    Saved timings are indexed by these letters: change this and the cached
    voice/*.json files are stale."""
    text = re.sub(r"\.(?=\w)", " dot ", text.lower()).replace("+", " plus ")
    text = text.replace(":=", " colon equals ").replace("/", " slash ")
    text = re.sub(r"\d", lambda m: f" {DIGITS[int(m[0])]} ", text)
    text = re.sub(r"\bc\b", " see ", text)  # the recogniser may write either
    return re.sub(rf"[^a-z{HINDI}]", "", text)


def runs(text):
    """Split narration into [language, text] runs. A sentence with any Devanagari
    in it is read by the Hindi voice, and neighbours in one language stay together."""
    out = []
    for sentence in re.findall(r"\S.*?(?:[.!?\u0964](?=\s|$)|$)", spoken(text), re.S):
        language = "hi" if re.search(f"[{HINDI}]", sentence) else "en"
        if out and out[-1][0] == language:
            out[-1][1] += " " + sentence
        else:
            out.append([language, sentence])
    return out


def clip(text):
    voices = VOICE + (f"|{HINDI_VOICE}" if re.search(f"[{HINDI}]", text) else "")
    return CACHE / "voice" / f"{hashlib.sha256(f'{voices}|{spoken(text)}'.encode()).hexdigest()[:16]}.wav"


def speak(language, text):
    engine, _, name = (HINDI_VOICE if language == "hi" else VOICE).partition(":")
    command, variable, extra = ENGINES[engine]
    pcm = subprocess.run(["nice", command], input=text.encode(), env=os.environ | extra | {variable: name},
                         stdout=subprocess.PIPE, check=True).stdout
    if not pcm:
        raise RuntimeError(f"{engine}:{name} returned no audio for: {text}")
    return pcm


def synthesise(text):
    path = clip(text)
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm, spans = b"", []
    for language, part in runs(text):
        if pcm:
            pcm += bytes(int(PAUSE * RATE) * 2)
        start = len(pcm) / 2 / RATE
        pcm += speak(language, part)
        spans.append([language, part, start, len(pcm) / 2 / RATE])
    path.with_suffix(".runs").write_text(json.dumps(spans))
    part = path.with_suffix(".part")
    with wave.open(str(part), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes(pcm)
    part.rename(path)


def match(text, audio, model):
    """When each letter of an English run is spoken, by matching a transcript to it."""
    from difflib import SequenceMatcher
    segments, _ = model.transcribe(audio, language="en", word_timestamps=True, condition_on_previous_text=False)
    words = [w for s in segments for w in s.words]
    heard, times = "", []
    for w in words:
        part = letters(w.word)
        heard += part
        times += list(np.linspace(w.start, w.end, len(part), endpoint=False))
    said, length = letters(text), len(audio) / 16000
    at, when = [], []
    for block in SequenceMatcher(None, said, heard, autojunk=False).get_matching_blocks():
        at += range(block.a, block.a + block.size)
        when += times[block.b:block.b + block.size]
    known = set(at)
    grid = np.interp(np.arange(len(said)), at + [len(said)], when + [length])
    missed, i = [], 0
    for word in text.split():
        n = len(letters(word))
        if n and sum(k in known for k in range(i, i + n)) < n / 2:
            missed.append(word)
        i += n
    return grid, missed, "".join(w.word for w in words).strip()


def align(text, model):
    path = clip(text)
    out = path.with_suffix(".json")
    if out.exists():
        return
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ar", "16000", "-f", "s16le", "-"],
                         stdout=subprocess.PIPE, check=True).stdout
    audio = np.frombuffer(pcm, "<i2").astype("float32") / 32768
    length = len(audio) / 16000
    saved = path.with_suffix(".runs")
    spans = json.loads(saved.read_text()) if saved.exists() else [["en", spoken(text), 0, length]]
    times, missed, heard = [], [], []
    for language, part, start, end in spans:
        if language == "hi":
            # The recogniser only knows English. A Hindi run is short and its ends
            # are exact, so spacing its letters evenly is close enough.
            times += list(np.linspace(start, end, len(letters(part)), endpoint=False))
            continue
        grid, bad, words = match(part, audio[int(start * 16000):int(end * 16000)], model)
        times += list(grid + start)
        missed += bad
        heard.append(words)
    out.write_text(json.dumps({"length": length, "missed": missed, "heard": " ".join(heard),
                               "times": [round(float(t), 3) for t in np.maximum.accumulate(times + [length])]}))


class Timing:
    """When each phrase of one narration line is spoken, in seconds from its start."""

    def __init__(self, text):
        self.text, self.path = text, clip(text)
        with wave.open(str(self.path)) as w:
            self.length = w.getnframes() / w.getframerate()
        data = json.loads(self.path.with_suffix(".json").read_text())
        self.times, self.heard = data["times"], data["heard"]
        # Spelled-out letters come back joined up ("V C" as "VC"), so they prove nothing.
        self.missed = [w for w in data["missed"] if len(w.strip(".,?!")) > 1]

    def at(self, phrase):
        start = self.text.find(phrase)
        if start < 0:
            raise ValueError(f"{phrase!r} is not in the narration: {self.text!r}")
        return self.times[min(len(letters(spoken(self.text[:start]))), len(self.times) - 1)]

    def sentences(self):
        """(start, end, sentence) for subtitles."""
        parts = [m for m in re.finditer(r"\S.*?(?:[.!?\u0964](?=\s|$)|$)", self.text)]
        starts = [0.0] + [self.times[len(letters(spoken(self.text[:m.start()])))] for m in parts[1:]]
        ends = starts[1:] + [self.length]
        return [(a, b, m[0]) for a, b, m in zip(starts, ends, parts)]
