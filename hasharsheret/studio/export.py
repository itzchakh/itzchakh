"""מכין את קבצי שולחן העבודה: נתוני כל השוטים, תמונות מוקטנות, קולות וסרטונים.

הרצה:  python -X utf8 hasharsheret/studio/export.py
הפלט:  פלטפורמה/אתר/  (index.html, film.json, f/ תמונות, v/ קולות, c/ סרטונים) ו־takes.json לרישום במסד הנתונים.
ההחלטות (אישורים, הערות, טייקים) נשמרות במסד הנתונים של הדף, לא כאן.
"""
import base64
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "grok"))
import build as g  # noqa: E402

OUT = HERE.parents[2] / "פלטפורמה" / "אתר"


def thumb_gray(path):
    """32x18 gray of the opening frame: the page matches an uploaded clip to its shot with it."""
    raw = g.ff(["-i", str(path), "-frames:v", "1", "-vf", "scale=32:18:flags=area,format=gray", "-f", "rawvideo"])
    return base64.b64encode(raw[:576]).decode()


def main():
    for d in ("f", "v", "c"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    voices = {}
    chapters, scenes, batches, shots, frames, gray, seeds = {}, {}, [], [], [], {}, {}
    chs, pos = g.load(), {}
    for b in g.batches(chs) + g.extras(chs):
        title = b["title"] + (f", חלק {'אבגד'[b['part'] - 1]}" if b["parts"] > 1 else "")
        nn = f"{b['n']:02d}"
        chapters.setdefault(b["chapter"], dict(n=b["chapter"], title=b["title"]))
        for i, c in enumerate(b["scenes"]):
            sid = f"{b['chapter']}.{i + 1}"
            scenes.setdefault(sid, dict(id=sid, chapter=b["chapter"], title=c["title"]))
        batches.append(dict(n=nn, title=title, shots=[s["id"] for s in b["shots"]]))
        for s in b["shots"]:
            if s["id"] in pos:  # a new take of a shot that is already on the line
                continue
            # a later shot sits right after its neighbour; batch numbers never decide the order
            pos[s["id"]] = pos[s["after"]] + 500 if "after" in s else (len(shots) + 1) * 1000
            scene = b["scenes"][s["scene"]]
            first, last = g.frame_prompts(s, scene)
            if s["lines"]:
                reel, data = voices.setdefault(s["id"][:2], bytearray()), g.audio(s)
                voice = [len(reel), len(data)]
                reel += data
            else:
                voice = None
            shots.append(dict(
                id=s["id"], scene=f"{b['chapter']}.{s['scene'] + 1}", pos=pos[s["id"]], he=s["he"], sec=s["sec"], film=s["film"], talks=s["talks"],
                voice=voice, last=s["last"], prompt=g.shot_prompt(s, scene), firstPrompt=first, lastPrompt=last,
                lines=[dict(who="קריין" if p["narrator"] else p["speaker"], text=p["text"], at=p["at"], end=round(p["at"] + p["dur"], 2),
                            kind="קריינות" if p["narrator"] else "מחוץ לפריים" if p["off"] else "ליפסינק") for p in s["lines"]]))
        g.clips(b)  # recognises new files and makes the small copies
    for c, reel in voices.items():  # one file per chapter; film.json holds each shot's [offset, length]
        (OUT / "v" / f"{c}.mp3").write_bytes(reel)
    for p in sorted((g.HERE / "frames").glob("*.png")):
        frames.append(p.stem)
        jpg = OUT / "f" / f"{p.stem}.jpg"
        if not jpg.exists() or jpg.stat().st_mtime < p.stat().st_mtime:
            jpg.write_bytes(g.ff(["-i", str(p), "-vf", "scale=1100:-2", "-q:v", "4", "-f", "mjpeg"]))
        if p.stem.endswith("_first"):
            gray[p.stem.removesuffix("_first")] = thumb_gray(p)
    count = {}
    for key, v in json.loads(g.CLIP_MAP.read_text(encoding="utf-8")).items():
        nn, name = key.split("/", 1)
        src = g.HERE / "batches" / nn / "clips" / name
        if not v["shot"] or not src.exists():
            continue
        count[v["shot"]] = k = count.get(v["shot"], 0) + 1
        tid = f"{v['shot']}_{k}"
        shutil.copy2(src, OUT / "c" / f"{tid}.mp4")
        seeds[tid] = dict(shot=v["shot"], src=f"c/{tid}.mp4", name=name, kind="try", batch=nn, heard=v["heard"], at=1797750000000 + k)
    (OUT / "film.json").write_text(json.dumps(dict(title="השרשרת", chapters=list(chapters.values()), scenes=list(scenes.values()), batches=batches, frames=frames, gray=gray, shots=shots), ensure_ascii=False), encoding="utf-8")
    (OUT.parent / "takes.json").write_text(json.dumps(seeds, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.copy2(HERE / "index.html", OUT / "index.html")
    files = [p for p in OUT.rglob("*") if p.is_file()]
    print(len(shots), "שוטים,", len(frames), "תמונות,", len(seeds), "סרטונים,", len(files), "קבצים,", round(sum(p.stat().st_size for p in files) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
