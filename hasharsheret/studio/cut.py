"""מחבר גרסה גסה מן הסרטונים שכבר מוכנים, לפי cut.txt.

הרצה:  python -X utf8 repo/hasharsheret/studio/cut.py שם_קובץ_פלט.mp4 תיקייה_זמנית [cut2.txt]
קורא את videos.json כדי לדעת איזה סרטון שייך לאיזה שוט; טייק מאוחר גובר על מוקדם.
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GRADE = {"-": "", "cool": ",colorbalance=rm=-0.02:gm=-0.02:bm=0.02:rh=-0.03:gh=-0.02:bh=0.02,eq=saturation=0.78", "warm": ",colorbalance=rm=.03:bm=-0.03:rh=.03:bh=-0.04"}
BED = {"out": "anoisesrc=color=brown:r=48000:a=0.5,highpass=f=120,lowpass=f=700,tremolo=f=0.15:d=0.5,volume=-29dB",
       "car": "anoisesrc=color=brown:r=48000:a=0.5,lowpass=f=220,volume=-31dB", "-": "anullsrc=r=48000:cl=mono"}


def run(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def gain(path):
    """One gain per clip: speech to about -17 LUFS, quiet ambience is lifted by 8 dB at most."""
    t = subprocess.run(["ffmpeg", "-i", str(path), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", t)[-1])
    return min(-17 - i, 8)


def main(out, tmp, plan="cut.txt"):
    tmp = Path(tmp)
    tmp.mkdir(parents=True, exist_ok=True)
    src = {}
    for k, v in json.loads((HERE.parent / "grok/videos.json").read_text(encoding="utf-8")).items():
        src[v["shot"]] = ROOT / "סרטונים_גרוק" / f"מנה_{k}"
    cuts, voices = [], []
    for l in (HERE / plan).read_text(encoding="utf-8").splitlines():
        if l.strip() and l[0] != "#":
            (voices if l[0] == "+" else cuts).append([x.strip() for x in l.lstrip("+").split("|")])
    level, start, parts = {}, [], []
    t = 0.0
    for n, (shot, a, b, dur, crop, grade, sound, fade, bed) in enumerate(cuts, 1):
        a, b = float(a), float(b)
        d = round((b - a if dur == "-" else float(dur)) * 24) / 24
        s_shot, s_at = (shot, a) if sound == "-" else (sound.split(":")[0], float(sound.split(":")[1]))
        still = shot.endswith(("_first", "_last"))  # a frame that waits for animation: slow push-in, no sound of its own
        if not still:
            level.setdefault(s_shot, gain(src[s_shot]))
        if still:
            pic = ["-i", HERE.parent / "grok/frames" / f"{shot}.png"]
            snd = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono"]
        else:
            pic, snd = ["-ss", a, "-t", b - a, "-i", src[shot]], ["-ss", s_at, "-t", d, "-i", src[s_shot]]
        v = f"[0:v]scale=3840:-2,zoompan=z='1+0.0007*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={int(d * 24) + 2}:s=1920x1080:fps=24" if still else f"[0:v]setpts=(PTS-STARTPTS)*{d / (b - a):.5f}"
        if crop != "-":
            x, y, w = map(float, crop.split(","))
            v += f",crop=iw*{w}:ih*{w}:iw*{x}:ih*{y}"
        v += ",scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1" + GRADE[grade]
        v += ",fps=24,tpad=stop_mode=clone:stop_duration=1"
        af = "afade=t=in:d=0.04,afade=t=out:st=%.3f:d=0.06" % (d - .06)
        if fade == "in":
            v += ",fade=t=in:d=0.6"
        if fade == "out":
            v += f",fade=t=out:st={d - .7:.3f}:d=0.7"
            af = f"afade=t=in:d=0.04,afade=t=out:st={d - .7:.3f}:d=0.7"
        v += f",drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='{shot}':x=36:y=h-58:fontsize=30:fontcolor=white@.75:borderw=2:bordercolor=black@.6[v]"
        g = f"{v};[1:a]aresample=48000,aformat=channel_layouts=mono,volume={level.get(s_shot, 0):.1f}dB,apad,atrim=0:{d:.4f},{af}[s];{BED[bed]},aformat=channel_layouts=mono,atrim=0:{d:.4f}[w];[s][w]amix=inputs=2:normalize=0:duration=first[a]"
        p = tmp / f"p{n:02d}.mov"
        run(*pic, *snd, "-filter_complex", g, "-map", "[v]", "-map", "[a]", "-t", f"{d:.4f}",
            "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", p)
        parts.append(p)
        start.append(t)
        print(f"{int(t // 60)}:{t % 60:04.1f}  {shot}  {d:.2f}")
        t += d
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    lines = {r["line_id"]: r for r in csv.DictReader((HERE.parent / "timeline/timeline.csv").open(encoding="utf-8-sig"))}
    inp, f, mix = [], "", "[0:a]"
    for i, (line, seg, off) in enumerate(voices, 1):
        r = lines[line]
        inp += ["-ss", float(r["start"]), "-t", float(r["dur"]) + .1, "-i", HERE.parent / "timeline/narration_master.wav"]
        f += f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-17:TP=-2,aresample=48000,adelay={int((start[int(seg) - 1] + float(off)) * 1000)}:all=1[n{i}];"
        mix += f"[n{i}]"
    f += f"{mix}amix=inputs={len(voices) + 1}:normalize=0:duration=first,alimiter=limit=0.8:level=0[a]"
    run("-f", "concat", "-safe", "0", "-i", lst, *inp, "-filter_complex", f, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "24", "-preset", "medium",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out)
    print("סך הכול", round(t, 1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
