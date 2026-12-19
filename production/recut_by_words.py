#!/usr/bin/env python3
"""Re-cut sessions whose length-based split landed on the wrong pause.

split_sessions.py matches pauses to lines by length only; short lines with inner pauses can slip.
Here the session is transcribed locally (faster-whisper, Hebrew) and each line boundary is put on the
longest silence near the point where the transcript moves from one script line to the next.

  python recut_by_words.py --in downloads --out audio_lines --sessions sessions.json --script script.txt 6 7
"""
import argparse, difflib, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "narration-to-timeline", "scripts"))
sys.path.insert(0, HERE)
from make_timeline import speech_segments  # noqa: E402
from gemini import parse_script  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--in", dest="inp", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--sessions", required=True)
ap.add_argument("--script", required=True)
ap.add_argument("--model", default="ivrit-ai/whisper-large-v3-turbo-ct2")
ap.add_argument("n", type=int, nargs="+")
a = ap.parse_args()
norm = lambda t: re.sub(r"[^א-ת0-9]", "", t)
sessions = json.load(open(a.sessions, encoding="utf-8"))
script = parse_script(a.script)
model = WhisperModel(a.model, device="cpu", compute_type="int8")
for n in a.n:
    src = os.path.join(a.inp, f"{n:02d}.wav")
    ids = sessions[n - 1]["lines"]
    segs, _ = model.transcribe(src, language="he", word_timestamps=True, condition_on_previous_text=False)
    words = [w for s in segs for w in s.words if norm(w.word)]
    # character-level alignment: heard text <-> script text
    heard, when = "", []
    for w in words:
        t = norm(w.word)
        when += [w.start + (w.end - w.start) * k / len(t) for k in range(len(t))]
        heard += t
    texts = [norm(script[i - 1][1]) for i in ids]
    full = "".join(texts)
    pos = {}
    for b in difflib.SequenceMatcher(None, full, heard, autojunk=False).get_matching_blocks():
        for k in range(b.size):
            pos[b.a + k] = b.b + k
    parts, total = speech_segments(src, -38, 0.2)
    gaps = [(p[1], q[0]) for p, q in zip(parts, parts[1:])]
    cuts, c = [], 0
    for t in texts[:-1]:
        c += len(t)
        left = max((when[pos[k]] for k in pos if c - 6 <= k < c), default=None)
        right = min((when[pos[k]] for k in pos if c <= k < c + 6), default=None)
        if left is None and right is None:
            sys.exit(f"session {n}: cannot locate a boundary")
        left = right - 1.5 if left is None else left
        right = left + 1.5 if right is None else right
        near = [g for g in gaps if g[1] > left - 0.3 and g[0] < right + 0.3 and (not cuts or g[0] > cuts[-1][0])]
        if not near:
            sys.exit(f"session {n}: no silence between {left:.2f} and {right:.2f}")
        cuts.append(max(near, key=lambda g: g[1] - g[0]))
    starts = [parts[0][0]] + [g[1] for g in cuts]
    ends = [g[0] for g in cuts] + [parts[-1][1]]
    for i, s, e in zip(ids, starts, ends):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, s - 0.05):.3f}", "-to", f"{e + 0.1:.3f}", "-i", src,
                        "-ac", "1", "-ar", "48000", os.path.join(a.out, f"line_{i:02d}.wav")], check=True)
        print(f"session {n:02d} line {i:3d}: {s:6.2f}-{e:6.2f}  {script[i - 1][1][:50]}")
