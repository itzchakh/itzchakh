"""מתמלל את הדיבור בסרטונים של גרוק, כדי לראות בטופס אם נאמרו המילים הנכונות.
הרצה אחרי build.py (ואז build.py שוב):  python -X utf8 hasharsheret/grok/clip_text.py
"""
import json
import subprocess

import numpy as np
from build import CLIP_MAP, CLIPS, load
from faster_whisper import WhisperModel

known = json.loads(CLIP_MAP.read_text(encoding="utf-8"))
shots = {s["id"]: s for c in load() for s in c["shots"]}
todo = [k for k, v in known.items() if v["shot"] and shots[v["shot"]]["talks"] and not v["heard"]]
model = WhisperModel("ivrit-ai/whisper-large-v3-turbo-ct2", device="cpu", compute_type="int8", cpu_threads=8) if todo else None
for k in todo:
    n, name = k.split("/", 1)
    path = next(p for d in CLIPS.glob(f"מנה_{n}*") for p in [d / name] if p.exists())
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    seg, _ = model.transcribe(np.frombuffer(raw, np.float32), language="he", beam_size=5, condition_on_previous_text=False)
    known[k]["heard"] = " ".join(f"[{s.start:.1f}-{s.end:.1f}] {s.text.strip()}" for s in seg) or "לא נשמע דיבור"
    print(known[k]["shot"], known[k]["heard"], "| צריך:", " ".join(p["text"] for p in shots[known[k]["shot"]]["lines"]))
CLIP_MAP.write_text(json.dumps(known, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
