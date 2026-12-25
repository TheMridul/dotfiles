---
name: lesson-video
description: Make short narrated teaching videos with Manim and a local voice, with animations timed to the spoken words, subtitles and automatic layout checks. Use when asked for a video, animation or visual explainer of a lesson, concept, program or backend system, including when teach-me turns a lesson into a video.
---

# Lesson videos

A lesson is one Python script. Each class in it becomes one narrated video. Everything runs on this machine: no key, no upload.

```fish
uv run ~/.agents/skills/lesson-video/build.py day02.py --draft   # 480p, into the cache
uv run ~/.agents/skills/lesson-video/build.py day02.py           # 1080p, into ./day02/
```

Add class names to build only those. The first build downloads Manim and a small speech recogniser. Keep the script in the project it teaches, next to the lesson's code.

## Workflow

1. **Get the facts by running them.** Every command, output and error message on screen must be copied from a real run on this machine.
2. **Plan the videos.** One question per video, 40 to 90 seconds each. Split a longer lesson. If the user has not seen a video on this course yet, build one and show it before making the rest.
3. **Write the script** (below), then build with `--draft`.
4. **Fix what the report lists.** It exits 1 on any finding. Silence one only when it is deliberate: `ALLOW = {"still": "the reason"}` on the class, or `mob.check_ok = True` on one object.
5. **Look at both contact sheets** the report names. `settled` is the end of each line, `moving` is just after each line starts. The checks do not judge whether a picture explains anything.
6. **Build without `--draft`**, and embed the MP4s in the reply.

You cannot hear the result. Say so, and ask about any word the user finds odd.

## Teaching rules

Follow `teach-me` for depth and learner checkpoints. For video in particular:

- Start from a question or something breaking, and name the idea as the answer. Delete `go.mod` and show the error before defining a module.
- Compare with what the learner knows. Mridul knows C++ well.
- Show, don't caption. On-screen words are labels of about six words or fewer. Never print the sentence being spoken.
- One new thing appears at a time, when its words are said. Clear the stage when the subject changes.
- One colour, one meaning, for the whole lesson: `ACCENT` for the new language, `WARM` for the known one, `BAD` for errors, `OK` for program output.
- Write narration to be spoken: whole sentences, plain words, no symbols the voice would have to guess at.
- End on an exercise when the lesson has one. Never show or say its answer.

## Script

```python
from lesson_kit import *
from lesson_kit.backend import *   # only for system diagrams

pronounce(("fmt", "F M T"), ("main.go", "main dot go"))   # spelled one way, said another

class Variables(Lesson):
    series, part, parts, name = "Go day 2", 1, 3, "Give a value a name"

    def construct(self):
        self.opening("Every expense needs an amount. Let's store one.")
        code = Code("amount := 250", 40, ACCENT)
        with self.say("Colon equals makes a new variable and works out its type.") as line:
            self.play(FadeIn(code), run_time=0.5)
            line.until("new variable")          # waits for these words
            self.play(Create(mark(code.find("amount"))), run_time=0.4)
        self.wait(1)
```

- Narration must be a plain string literal: the build voices it before rendering. `until()` takes an exact piece of that string.
- `say()` waits for the voice to finish, so never add your own waits to match audio.
- Text: `T(text, size)`, `Code(src, size, accent)` with `.find()`, `.line()`, `.focus()`, and `terminal(text, size, good=, bad=, dim=)`. Use 20 or larger. Never call Manim's `Text` directly, since it spaces small letters badly.
- Layout: `Panel(body, title)`, `mark(part)`, `level(a, b)` for a shared baseline, `self.typing(...)`, `self.clear_stage()`.
- Backend: `Client`, `Server`, `Database`, `Cache`, `Queue`, `connect(a, b)`, `send(arrow)`. [examples/request.py](examples/request.py) uses them all together except the queue.

## What the checks report

| Finding | Meaning |
|---|---|
| `overflow`, `off-frame` | Content spills out of its panel or the frame |
| `text-x-text`, `text-x-line`, `text-hidden`, `line-x-shape` | Things overlap or cross |
| `small-text` | Under size 18 |
| `late` | The picture for a phrase came more than 0.4 s after the words |
| `slow` | Animations ran on after the voice finished |
| `still` | Nothing moved for over 6 s of speech |
| `voice` | The recogniser heard something else. Often a homophone. Read what it heard, and use `pronounce()` if the word is really wrong |

After changing `checks.py`, run `uv run ~/.agents/skills/lesson-video/test_checks.py`.

## Voice

The narrator is Zoey from Phonon 31M, which Mridul chose, run on the CPU by [phonon-say](phonon-say) with every version pinned. `LESSON_VOICE` picks another as `engine:voice`, for example `kokoro:af_heart`. Keep one voice for a whole course. `phonon40:Zoey` is the larger, non-commercial model. It tested no better on lesson text, so it is not the default. To add an engine, add a command to `ENGINES` in `speech.py` that reads text on stdin and writes raw 24 kHz mono 16-bit audio to stdout. Clips and word timings are cached in `~/.cache/lesson-video/voice`, so only edited lines are voiced again.

### Hindi lines

Off by default. Narrate in English only, unless Mridul asks for Hindi in that lesson. When asked, write it in Devanagari inside a normal `say()` string: `"Go prints Hello, World. देखा? इतना ही आसान है।"`. Any sentence containing Devanagari goes to the Hindi voice, `phonon-hi:Rahul`, or whatever `LESSON_HINDI_VOICE` names.

- Two or three short asides a video: a nudge, a reaction, a wrap-up. Teach the idea itself in English.
- Switch language only between sentences. English terms inside a Hindi sentence are fine (`go run दो काम करता है।`).
- The checks do not listen to Hindi, and `until()` is only approximate inside a Hindi sentence. Aim cues at English words or at the start of the Hindi sentence.
- The Hindi model is CC BY-NC 4.0, so a video that uses it cannot be used commercially. It is gated: [phonon-say](phonon-say) says where its files go.

`checks.py` and `backend.py` adapt MIT-licensed code. Keep [THIRD_PARTY.md](THIRD_PARTY.md) with them.
