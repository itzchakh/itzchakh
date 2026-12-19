"""מוצא את נקודת החיתוך בתוך שורות ארוכות (splits.txt), לפי תמלול מקומי ושקט. פלט: split_times.json"""
import csv
import difflib
import json
import re
import subprocess
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

HERE = Path(__file__).resolve().parent
TL = HERE.parent / "timeline"
SR = 16000
lines = {int(r["line_id"][1:]): r for r in csv.DictReader(open(TL / "timeline.csv", encoding="utf-8-sig"))}
splits = [[c.strip() for c in l.split("|")] for l in (HERE / "splits.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(TL / "narration_master.flac"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout
audio = np.frombuffer(raw, np.float32)
model = WhisperModel("ivrit-ai/whisper-large-v3-turbo-ct2", device="cpu", compute_type="int8")
words = lambda t: re.findall(r"[\w']+", t)
out = {}
for n, marker in splits:
    n, r = int(n), lines[int(n)]
    text, start, dur = r["text"], float(r["start"]), float(r["dur"])
    clip = audio[int(start * SR):int((start + dur) * SR)]
    k = len(words(text[:text.index(marker)]))
    heard = [w for s in model.transcribe(clip, language="he", word_timestamps=True)[0] for w in s.words]
    want, got = words(text), [re.sub(r"[^\w']", "", w.word) for w in heard]
    t = None
    for a, b, size in difflib.SequenceMatcher(None, want, got, autojunk=False).get_matching_blocks():
        if a <= k < a + size:
            t = heard[b + k - a].start
    how = "word"
    if t is None:
        t, how = dur * text.index(marker) / len(text), "estimate"
    win = 0.45 if how == "word" else 1.2
    env = np.convolve(np.abs(clip), np.ones(int(.08 * SR)) / int(.08 * SR), "same")
    lo, hi = int(max(0, t - win) * SR), int(min(dur, t + 0.15 if how == "word" else t + win) * SR)
    cut = (lo + int(np.argmin(env[lo:hi]))) / SR
    out[n] = round(cut, 2)
    print(n, how, f"word {t:.2f} cut {cut:.2f} of {dur} level {env[int(cut * SR)] / env.max():.3f}", marker)
(HERE / "split_times.json").write_text(json.dumps(out, indent=0))
