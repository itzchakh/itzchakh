#!/usr/bin/env python3
"""Paste-ready AI Studio sessions for "השרשרת": one voice (and one mood) per session, max 14 lines each.
Writes tts_sessions/NN_*.txt, sessions.json (for ../production/split_sessions.py) and one combined guide."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(HERE, "voices.json"), encoding="utf-8"))
NARR = "קריינות"
# (speaker, scene prefix) -> extra mood: separate session with its own delivery
MOODS = {
    ("פרידה", "א2"): ("צעקה", "Read this in Hebrew as a young mother fighting for her life, screaming, breathless, desperate, raw. Not theatrical."),
    ("פרידה", "א7"): ("רמפה", "Read this in Hebrew as a young mother in shock, hollow, very quiet and strangely calm."),
    ("ונדה", "א10"): ("גוססת", "Read this in Hebrew as a very old dying woman, whispering, breaking off mid-sentence."),
    ("זלמן הזקן", "ב9"): ("מבוהל", "Read this in Hebrew as a very old man in panic in an emergency room, breathless, half-shouting."),
    ("זלמן הזקן", "ב10"): ("הזיהוי", "Read this in Hebrew as a very old man, first indignant, then slowly realizing he stands before his lost daughter: trembling, whispering, awed."),
    ("חיה", "ב10"): ("הזיהוי", "Read this in Hebrew as a woman of 57 meeting the father she never knew: barely audible, choked, very slow."),
    ("זופיה", "א2"): ("מאבק", "Read this in Hebrew as a harsh village woman in a physical struggle, grunting and shouting."),
}
lines, scene = [], ""
for raw in open(os.path.join(HERE, "script_annotated.txt"), encoding="utf-8"):
    s = raw.strip()
    if s.startswith("## "):
        scene = s[3:].split(".")[0].strip(); continue
    if not s or s.startswith("#") or s.startswith(">"):
        continue
    spk, text = NARR, s
    m = re.match(r"^\**([^:\"״,،]{1,30}?)\**\s*:\s*(.+)$", s)
    if m and len(m.group(1).split()) <= 3:
        spk, text = m.group(1).strip(), re.sub(r"^\(.*?\)\s*", "", m.group(2).strip())
    lines.append((spk, text, scene))

def pron(t):
    for k, r in sorted(cfg["pron"].items(), key=lambda kv: -len(kv[0])):
        t = t.replace(k, r)
    return t

groups, order = {}, []
for i, (spk, text, sc) in enumerate(lines, 1):
    mood = MOODS.get((spk, sc))
    key = (spk, mood[0] if mood else "")
    if key not in groups:
        groups[key] = {"style": mood[1] if mood else cfg["voices"][spk]["style"], "items": []}
        order.append(key)
    groups[key]["items"].append((i, text))
order.sort(key=lambda k: (k[0] != NARR, groups[k]["items"][0][0]))

out = os.path.join(HERE, "tts_sessions"); os.makedirs(out, exist_ok=True)
for f in os.listdir(out): os.remove(os.path.join(out, f))
sessions, guide, n = [], [], 0
for spk, mood in order:
    g = groups[(spk, mood)]; items = g["items"]
    k = -(-len(items) // 14); size = -(-len(items) // k)
    chunks = [items[j:j + size] for j in range(0, len(items), size)]
    for ci, ch in enumerate(chunks, 1):
        n += 1
        label = spk + (f" ({mood})" if mood else "") + (f" חלק {ci}" if len(chunks) > 1 else "")
        name = f"{n:02d}_" + re.sub(r"[ ()]+", "_", label).strip("_")
        voice = cfg["voices"][spk]["voice"]
        body = f"{g['style']} Pause for a full two seconds between paragraphs.\n\n" + "\n\n".join(pron(t) for _, t in ch) + "\n"
        open(os.path.join(out, name + ".txt"), "w", encoding="utf-8").write(body)
        sessions.append({"file": name, "speaker": spk, "voice": voice, "lines": [i for i, _ in ch]})
        guide.append(f"{'=' * 50}\nסשן {n:02d} · קול: {voice} · {label} · {len(ch)} שורות · שם הקובץ: {n:02d}.wav\n{'=' * 50}\n{body}")
json.dump(sessions, open(os.path.join(out, "sessions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
head = f"""הקלטת הקריינות והדיאלוג ב־AI Studio · השרשרת · {n} סשנים · {len(lines)} שורות

איך עושים:
1. פותחים את aistudio.google.com/generate-speech
2. בצד בוחרים Single-speaker audio, ובשדה Voice את הקול שכתוב בכותרת של הסשן.
3. מוחקים את מה שכתוב בתיבה ומדביקים את כל הבלוק של הסשן: גם השורה באנגלית וגם העברית.
4. Run, מקשיבים, ואם טוב מורידים.
5. שומרים בשם שמתחיל במספר הסשן: 01.wav, 02.wav וכן הלאה.
6. לכל סשן פותחים שיחה חדשה (New chat), כדי שכל קול יוקלט לבד.
7. מעלים לי את כל הקבצים, ואני חותך כל אחד לשורות ובונה את התזמון.
טיפ: אפשר לפתוח כמה לשוניות של AI Studio במקביל, סשן אחד בכל לשונית.

"""
open(os.path.join(HERE, "הקלטה_AI_Studio_השרשרת.txt"), "w", encoding="utf-8").write(head + "\n".join(guide))
for s in sessions: print(s["file"], s["voice"], len(s["lines"]))
