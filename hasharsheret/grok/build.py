"""בונה טופס לכל מנה של הסוכן של גרוק (עד 14 תמונות), מתוך chapters/*.txt.

מודולרי: פרק = קובץ אחד. שורת "=" היא סצנה, שורת "-" היא שוט:
  = שם הסצנה | דף לוקיישן | תאורה באנגלית | תאורה בעברית
  - מה קורה | דמויות ואביזרים | הפריים הפותח | התנועה | שורות (o לפני מספר = קול מחוץ לפריים, a/b = חצי שורה) | סוגר
השדה האחרון הוא רשות: new = פריים סוגר חדש, או מספר שוט בפרק שהפריים הפותח שלו סוגר את השוט הזה.
בלעדיו הסוגר נבחר לבד: השוט הבא שבו אותה דמות מדברת באותה סצנה (אם אין ביניהם שוט שקט), ואם אין, פריים סוגר חדש.

סרטונים: כל mp4 בתיקייה "סרטונים_גרוק/מנה_NN" שליד המאגר משויך לבד לשוט שהפריים הפותח שלו דומה לו, ומוטמע בטופס מוקטן.
כמה סרטונים לאותו שוט = כמה טייקים. השיוך נשמר ב־videos.json ואפשר לתקן שם ידנית (shot). heard = מה שנשמע בסרטון (clip_text.py).

תמונות: frames/05-03_first.png ו־frames/05-03_last.png. כשהן קיימות הן נכנסות לטופס.
הרצה:  python -X utf8 hasharsheret/grok/build.py [מספרי מנות]
"""
import base64
import csv
import functools
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MASTER = ROOT / "timeline" / ("narration_master.wav" if (ROOT / "timeline" / "narration_master.wav").exists() else "narration_master.flac")
MAX_IMAGES, GAP, PAD = 14, 0.35, 0.15
CLIPS, CLIP_MAP, TAKES = ROOT.parent.parent / "סרטונים_גרוק", HERE / "videos.json", 4  # TAKES: כמה ניסיונות לשוט כלולים (חבילת סטנדרט)
REVIEW = ROOT.parent.parent / "בקרת_איכות"
PROPS = {
    "coat": ("REF_props_v1", "THE COAT: large roomy heavy warm-grey herringbone wool, knee-length, double-breasted, six large dark horn buttons, wide lapels, two big bulging patch pockets, dark-brown satin lining with a hidden pocket over the heart"),
    "neck": ("REF_props_v1", "THE NECKLACE: small oval slightly domed yellow-gold pendant on a thin gold chain, hand-engraved five-petal flower with one curved leaf on the front; the engraved back is never visible"),
    "extras": ("REF_extras_az_v1", ""), "extras2": (None, ""), "extras3": (None, ""),
}
STYLE = ("3D animation movie still, rendered in authentic Disney Pixar style using Unreal Engine 5 / Octane Render with full ray tracing. "
         "Smooth stylized characters, soft clay materials, subsurface scattering (SSS) on skin, volumetric lighting, ray-traced soft shadows, cinematic color grade. 16:9.")
RULES = ("No text, letters or numbers anywhere; papers and signs are blank. No crosses, churches, domes, minarets or religious symbols. "
         "Modest period clothing; married Jewish women keep all hair covered; Jewish men keep their heads covered. "
         "No physical contact between men and women. No blood, wounds or bodies.")


def rows(path):
    return [[c.strip() for c in l.split("|")] for l in path.read_text(encoding="utf-8").splitlines() if l.strip() and l[0] != "#"]


CAST = {r[0]: dict(he=r[1], en=r[2], ref=None if r[3] == "-" else r[3], side=r[4], look=r[5], voice=r[6]) for r in rows(HERE / "cast.txt")}
LINES = {int(r["line_id"][1:]): r for r in csv.DictReader(open(ROOT / "timeline" / "timeline.csv", encoding="utf-8-sig"))}
SPLITS = {int(a): b for a, b in rows(HERE / "splits.txt")}
DROPPED = {r[0] for r in rows(HERE / "dropped.txt")}  # recorded, but no longer in the film
CUTS = {int(k): v for k, v in json.loads((HERE / "split_times.json").read_text()).items()}


def piece(token):
    """o40a -> speaker, text, start, duration in the master recording."""
    m = re.fullmatch(r"(o?)(\d+)([ab]?)", token)
    n, half = int(m[2]), m[3]
    r = LINES[n]
    start, dur, text = float(r["start"]), float(r["dur"]), r["text"]
    if half:
        at, cut = text.index(SPLITS[n]), CUTS[n]
        text, start, dur = (text[:at].strip(), start, cut) if half == "a" else (text[at:], start + cut, dur - cut)
    return dict(id=token, n=n, half=half, off=bool(m[1]), speaker=r["speaker"], text=text, start=start, dur=dur)


def load():
    chapters = []
    for path in sorted((HERE / "chapters").glob("ch*.txt")):
        raw = path.read_text(encoding="utf-8").splitlines()
        num, title = [x.strip() for x in raw[0].split("|")]
        shots, scenes = [], []
        for l in raw[1:]:
            if not l.strip():
                continue
            f = [c.strip() for c in l[1:].split("|")]
            if l[0] == "=":
                scenes.append(dict(title=f[0], loc=None if f[1] == "-" else f[1], light=f[2], light_he=f[3]))
                continue
            assert 5 <= len(f) <= 6, (path.name, l)
            who = [w for w in f[1].split(",") if w and w != "-"]
            for w in who:
                assert w in CAST or w in PROPS, (path.name, w)
            s = dict(id=f"{num}-{len(shots) + 1:02d}", chapter=num, i=len(shots), scene=len(scenes) - 1, he=f[0], who=who,
                     frame=f[2], motion=f[3], lines=[piece(t) for t in f[4].split()], end=f[5] if len(f) > 5 else "")
            t = 0.0 + PAD
            for p in s["lines"]:
                p["narrator"] = p["speaker"] == "קריינות"
                p["key"] = next((w for w in who if w in CAST and CAST[w]["he"] == p["speaker"]), None)
                assert p["narrator"] or p["off"] or p["key"], (s["id"], p["id"], p["speaker"], who)
                p["at"], t = round(t, 2), t + p["dur"] + GAP
            s["film"] = round(t - GAP + PAD, 2) if s["lines"] else 4.0
            assert s["film"] <= 10.0, (s["id"], s["film"])
            s["sec"] = 6 if s["film"] <= 6 else 10
            s["talks"] = any(p["key"] and not p["off"] for p in s["lines"])
            shots.append(s)
        for s in shots:
            if s["end"] and s["end"] != "new":
                s["last"] = f"{num}-{int(s['end']):02d}_first"
                continue
            nxt = None
            if not s["end"] and s["talks"]:
                for x in shots[s["i"] + 1:s["i"] + 5]:
                    # a silent shot is an action beat: after it the light, place or hands have changed
                    if x["scene"] != s["scene"] or not x["lines"]:
                        break
                    if x["talks"] and set(x["who"]) == set(s["who"]):
                        nxt = x
                        break
            s["last"] = f"{nxt['id']}_first" if nxt else f"{s['id']}_last"
        chapters.append(dict(num=num, title=title, scenes=scenes, shots=shots))
    used = sorted((p["n"], p["half"]) for c in chapters for s in c["shots"] for p in s["lines"])
    want = sorted((n, h) for n in LINES for h in (("a", "b") if n in SPLITS else ("",)) if f"{n}{h}" not in DROPPED)
    assert used == want, (set(want) ^ set(used), [u for u in used if used.count(u) > 1])
    return chapters


def images(shots):
    out = []
    for s in shots:
        for k in (f"{s['id']}_first", s["last"]):
            if k not in out:
                out.append(k)
    return out


def batches(chapters):
    out = []
    for c in chapters:
        shots = c["shots"]

        @functools.lru_cache(None)
        def best(i):
            if i == len(shots):
                return (0, 0.0, ())
            opts = []
            for j in range(i + 1, len(shots) + 1):
                k = len(images(shots[i:j]))
                if k > MAX_IMAGES:
                    break
                n, cost, cut = best(j)
                clean = j == len(shots) or shots[j]["scene"] != shots[j - 1]["scene"]
                opts.append((n + 1, cost + (k / 10) ** 2 + (0 if clean else 0.6), (j,) + cut))
            return min(opts)
        i, cuts = 0, best(0)[2]
        for p, j in enumerate(cuts, 1):
            out.append(dict(chapter=c["num"], title=c["title"], part=p, parts=len(cuts), scenes=c["scenes"], shots=shots[i:j], all={s["id"]: s for s in shots}))
            i = j
    # chapter 00 is the cold open: batch 0, so every later batch keeps its number
    taken, n = {int(p.stem) for p in (HERE / "extra").glob("*.txt")}, 0 if out[0]["chapter"] == "00" else 1
    for b in out:
        while n in taken:  # a number that was already sent as a later batch stays with it
            n += 1
        b["n"], n = n, n + 1
    return out


def extras(chapters):
    """Later batches in running order, from extra/NN.txt. Their number says nothing about the place in the film.
      NN | title
      + id > the shot it comes after | the same fields as a chapter line (closing: new, or the name of a frame)
      * id of an existing shot that needs a new take
    """
    known, out = {s["id"]: (c, s) for c in chapters for s in c["shots"]}, []
    for path in sorted((HERE / "extra").glob("*.txt")):
        raw = [l for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
        n, title = [x.strip() for x in raw[0].split("|")]
        shots, c = [], None
        for l in raw[1:]:
            f = [x.strip() for x in l[1:].split("|")]
            if l[0] == "*":
                c, s = known[f[0]]
                shots.append(s)
                continue
            sid, after = [x.strip() for x in f[0].split(">")]
            c, a = known[after]
            assert not f[5], "dialogue in a new shot is not supported yet"
            shots.append(dict(id=sid, after=after, chapter=c["num"], scene=a["scene"], he=f[1], who=[w for w in f[2].split(",") if w and w != "-"], frame=f[3], motion=f[4],
                              lines=[], film=5.0, sec=6, talks=False, last=f"{sid}_last" if f[6] == "new" else f[6]))
        assert len({s["chapter"] for s in shots}) == 1, "one chapter per batch"
        assert len(images(shots)) <= MAX_IMAGES, path.name
        out.append(dict(n=int(n), chapter=c["num"], title=title, part=1, parts=1, extra=True, scenes=c["scenes"], shots=shots, all={s["id"]: s for s in shots}))
    return out


def ff(args):
    return subprocess.run(["ffmpeg", "-v", "error", *args, "-"], check=True, capture_output=True).stdout


def uri(mime, data):
    return f"data:{mime};base64," + base64.b64encode(data).decode()


@functools.lru_cache(None)
def thumb(path, width):
    return uri("image/jpeg", ff(["-i", str(path), "-vf", f"scale={width}:-2", "-q:v", "5", "-f", "mjpeg"]))


def gray(path):
    raw = ff(["-i", str(path), "-map", "0:v:0", "-frames:v", "1", "-vf", "scale=64:36,format=gray", "-f", "rawvideo"])
    return raw[:64 * 36]


def clips(b):
    """Videos of this batch by shot: {shot id: [take, ...]}, oldest take first."""
    known = json.loads(CLIP_MAP.read_text(encoding="utf-8")) if CLIP_MAP.exists() else {}
    firsts, out = None, {}
    found = [v for d in CLIPS.glob(f"מנה_{b['n']:02d}*") for v in d.glob("*.mp4")] if CLIPS.exists() else []
    for v in sorted(found, key=lambda v: (v.stat().st_mtime, v.name)):
        key = f"{b['n']:02d}/{v.name}"
        if key not in known:
            firsts = firsts or {s["id"]: gray(p) for s in b["shots"] if (p := HERE / "frames" / f"{s['id']}_first.png").exists()}
            g = gray(v)
            score = sorted((sum(abs(x - y) for x, y in zip(g, f)) / len(g), i) for i, f in firsts.items())
            sure = score and score[0][0] < 14 and (len(score) == 1 or score[1][0] - score[0][0] > 1.5)
            known[key] = dict(shot=score[0][1] if sure else "", heard="")
            print("  סרטון", v.name, "->", known[key]["shot"] or "לא זוהה, צריך לרשום shot ב־videos.json")
        if known[key]["shot"]:
            small = HERE / "batches" / f"{b['n']:02d}" / "clips" / f"{v.stem}.mp4"
            if not small.exists() or small.stat().st_mtime < v.stat().st_mtime:
                small.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(v), "-map", "0:v:0", "-map", "0:a:0?", "-vf", "scale=854:-2", "-c:v", "libx264", "-crf", "27",
                                "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(small)], check=True)
            out.setdefault(known[key]["shot"], []).append(dict(name=v.name, src=uri("video/mp4", small.read_bytes()), heard=known[key].get("heard", "")))
    if found:
        CLIP_MAP.write_text(json.dumps(known, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


def audio(shot):
    """The shot's voices only, at the times listed in the prompt."""
    if not shot["lines"]:
        return None
    parts, labels = [], ""
    for i, p in enumerate(shot["lines"]):
        a, b = max(0, p["start"] - (0 if p["half"] == "b" else 0.05)), p["start"] + p["dur"] + (0 if p["half"] == "a" else 0.1)
        ms = int(p["at"] * 1000)
        parts.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,adelay={ms}:all=1[a{i}]")
        labels += f"[a{i}]"
    graph = ";".join(parts) + f";{labels}amix=inputs={len(shot['lines'])}:normalize=0,apad=whole_dur={shot['film']},atrim=0:{shot['film']}[o]"
    return ff(["-i", str(MASTER), "-filter_complex", graph, "-map", "[o]", "-ac", "1", "-b:a", "128k", "-f", "mp3"])


def refs(shot, scene):
    r = [CAST[w]["ref"] if w in CAST else PROPS[w][0] for w in shot["who"]] + [scene["loc"]]
    return [x for x in dict.fromkeys(r) if x]


def frame_prompts(s, scene):
    light = scene["light"] + (" (use only the part of this light that fits this exact moment)" if "then" in scene["light"] or "gradually" in scene["light"] else "")
    looks = [f"{CAST[w]['en']} ({CAST[w]['look']})" for w in s["who"] if w in CAST] + [PROPS[w][1] for w in s["who"] if w in PROPS and PROPS[w][1]]
    people = [w for w in s["who"] if w in CAST]
    side = " ".join(f"{CAST[w]['en']} is on the {CAST[w]['side']} side of the frame." for w in people if len(people) > 1 and CAST[w]["side"] != "center")
    talk = " Faces of speaking characters are within 30 degrees of the camera, mouth fully visible and unobstructed, lips closed." if s["talks"] else ""
    match = ("Match the attached reference sheets exactly (faces, clothing, location). " if refs(s, scene) else "")
    first = (f"{STYLE}\nFIRST FRAME of shot {s['id']}: {s['frame']}.{(' ' + side) if side else ''}{talk}\n"
             + (f"Characters and props: {'; '.join(looks)}.\n" if looks else "") + f"Lighting: {light}.\n{match}{RULES}")
    last = (f"Now create the LAST FRAME of the same shot {s['id']}, {s['sec']} seconds later. Same 3D Pixar render, same faces, clothing, location, lens and light as the first frame you just made. "
            f"Show only the final moment, after this movement has finished: {s['motion']}.{' Lips closed.' if s['talks'] else ''}\nLighting: {light}.\n{RULES}")
    return first, last


def shot_prompt(s, scene):
    out = [f"Setting and light: {scene['light']}.", f"Camera and movement: {s['motion']}."]
    people = [w for w in s["who"] if w in CAST and w != "baby"]
    speakers = []
    for p in s["lines"]:
        span = f"{p['at']:.1f}-{p['at'] + p['dur']:.1f}s"
        if p["narrator"]:
            continue
        if p["off"]:
            out.append(f"{span}: an off-screen voice is added later in editing. Do not generate it; the person on screen listens with a closed mouth.")
        else:
            c = CAST[p["key"]]
            speakers.append(p["key"])
            pos = f", on the {c['side']} side," if len(people) > 1 and c["side"] != "center" else ""
            out.append(f"{span}: {c['en']}{pos} says in Hebrew ({c['voice']}): \"{p['text']}\"")
    if speakers:
        quiet = [CAST[w]["en"] for w in people if w not in speakers]
        out.append("Clear natural Hebrew lip movement, mouth fully visible, closed again when the line ends."
                   + (f" {' and '.join(quiet)} listen{'s' if len(quiet) == 1 else ''} with a closed mouth." if quiet else ""))
    else:
        out.append("Nobody speaks on screen: all mouths stay closed. Natural ambient sound only, no voices.")
    return "\n".join(out)


def build(b, total):
    folder = HERE / "batches" / f"{b['n']:02d}"
    folder.mkdir(parents=True, exist_ok=True)
    shots, shared, takes = [], {}, clips(b)
    for s in b["shots"]:
        scene = b["scenes"][s["scene"]]
        first, last = frame_prompts(s, scene)
        mp3 = audio(s)
        if mp3:
            (folder / f"{s['id']}.mp3").write_bytes(mp3)
        names = refs(s, scene)
        for r in names:
            shared[r] = thumb(ROOT / "refs" / f"{r}.png", 420)
        shots.append(dict(id=s["id"], scene=s["scene"], he=s["he"], sec=s["sec"], film=s["film"], refs=names, first=first, lastPrompt=last, last=s["last"],
                          prompt=shot_prompt(s, scene), talks=s["talks"], takes=takes.get(s["id"], []), audio=uri("audio/mpeg", mp3) if mp3 else None,
                          lines=[dict(who="קריין" if p["narrator"] else p["speaker"], text=p["text"], at=p["at"], end=round(p["at"] + p["dur"], 2),
                                      kind="קריינות" if p["narrator"] else "מחוץ לפריים" if p["off"] else "ליפסינק") for p in s["lines"]]))
    frames = {}
    for k in images(b["shots"]) + [f"{s['id']}_last" for s in b["shots"]]:
        p = HERE / "frames" / f"{k}.png"
        if p.exists():
            frames[k] = thumb(p, 1100)
    used = {s["scene"] for s in b["shots"]}
    title = b["title"] + (f", חלק {'אבגד'[b['part'] - 1]}" if b["parts"] > 1 else "")
    # closing frames that live in the next batch still need to be attached here
    data = dict(n=b["n"], total=total, chapter=b["chapter"], title=title, key=f"hasharsheret_grok_extra_{b['n']}" if b.get("extra") else f"hasharsheret_grok_{b['chapter']}_{b['part']}", max=MAX_IMAGES, included=TAKES,
                scenes=[dict(i=i, title=x["title"], light=x["light_he"]) for i, x in enumerate(b["scenes"]) if i in used],
                shots=shots, refs=shared, frames=frames)
    html = (HERE / "form_template.html").read_text(encoding="utf-8")
    fill = lambda: html.replace("__TITLE__", f"מנה {b['n']:02d}: {title}").replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    name = f"מנה_{b['n']:02d}_{title.replace(', ', '_').replace(' ', '_').replace(':', '').replace(chr(39), '')}.html"
    out = HERE / "forms"
    out.mkdir(exist_ok=True)
    for old in out.glob(f"מנה_{b['n']:02d}_*.html"):
        old.unlink()
    if takes:  # the form with the videos stays outside git: it is several MB and grows with every take
        REVIEW.mkdir(exist_ok=True)
        (REVIEW / name).write_text(fill(), encoding="utf-8", newline="\n")
        for s in shots:
            s["takes"] = []
    (out / name).write_text(fill(), encoding="utf-8", newline="\n")
    return name


def main():
    chapters = load()
    bs = batches(chapters) + extras(chapters)
    only = {int(a) for a in sys.argv[1:]}
    for b in bs:
        k = images(b["shots"])
        new = sum(x.endswith("_last") for x in k)
        line = f"{b['n']:02d} פרק {b['chapter']} {b['title']} {b['part']}/{b['parts']}: {len(b['shots'])} שוטים, {len(k)} תמונות ({new} סוגרים חדשים), {sum(s['film'] for s in b['shots']):.0f} שנ'"
        if not only or b["n"] in only:
            line += " -> " + build(b, len(bs))
        print(line)
    allk = {k for b in bs for k in images(b["shots"])}
    print(len(bs), "מנות,", sum(len(b["shots"]) for b in bs), "שוטים,", len(allk), "תמונות,", round(sum(s["film"] for b in bs for s in b["shots"]) / 60, 1), "דקות")


if __name__ == "__main__":
    main()
