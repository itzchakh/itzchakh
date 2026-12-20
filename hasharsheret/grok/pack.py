"""אורז מנה לגרוק: תמונות, קולות, טופס, zip ודף תמונות אחד לבדיקה.

הרצה:  python -X utf8 hasharsheret/grok/pack.py 3 4
הפלט:  מנות_לגרוק/מנה_NN_לגרוק(.zip), מנות_לגרוק/מנה_NN_כל_התמונות.jpg ותיקייה ריקה סרטונים_גרוק/מנה_NN לסרטונים המוכנים.
"""
import shutil
import sys

import build as g

OUT = g.ROOT.parent.parent / "מנות_לגרוק"
chapters = g.load()
for b in g.batches(chapters) + g.extras(chapters):
    if str(b["n"]) not in {str(int(a)) for a in sys.argv[1:]}:
        continue
    keys = g.images(b["shots"])
    missing = [k for k in keys if not (g.HERE / "frames" / f"{k}.png").exists()]
    assert not missing, (b["n"], "חסרות תמונות", missing)
    nn = f"{b['n']:02d}"
    form = next((g.HERE / "forms").glob(f"מנה_{nn}_*.html"))
    d = OUT / f"מנה_{nn}_לגרוק"
    shutil.rmtree(d, ignore_errors=True)
    (d / "images").mkdir(parents=True)
    (d / "audio").mkdir()
    for k in keys:
        shutil.copy2(g.HERE / "frames" / f"{k}.png", d / "images")
    for s in b["shots"]:
        if s["lines"]:
            shutil.copy2(g.HERE / "batches" / nn / f"{s['id']}.mp3", d / "audio")
    shutil.copy2(form, d / f"טופס_מנה_{nn}.html")
    shutil.make_archive(str(d), "zip", d)
    cols, rows = 3, -(-len(keys) // 3)
    inputs = [x for k in keys for x in ("-i", str(g.HERE / "frames" / f"{k}.png"))]
    graph = "".join(f"[{i}]scale=640:360,setsar=1,format=rgb24[v{i}];" for i in range(len(keys)))
    graph += "".join(f"[v{i}]" for i in range(len(keys))) + f"xstack=inputs={len(keys)}:fill=white:layout=" + "|".join(f"{i % cols * 650}_{i // cols * 370}" for i in range(len(keys)))
    g.subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", graph, "-frames:v", "1", "-q:v", "3", str(OUT / f"מנה_{nn}_כל_התמונות.jpg")], check=True)
    (g.CLIPS / f"מנה_{nn}").mkdir(parents=True, exist_ok=True)
    print(nn, len(keys), "תמונות,", len(list((d / "audio").iterdir())), "קולות")
