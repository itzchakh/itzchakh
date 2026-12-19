"""בונה טופס תיקונים HTML עצמאי לדפי הרפרנס של "השרשרת".

התמונות והקול מוטמעים בקובץ, כך שהוא נפתח גם בטלפון בלי התיקייה לידו.
שימוש (משורש הריפו):  python production/make_ref_review_form.py
"""
import base64
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "hasharsheret"
OUT = ROOT / "review" / "טופס_תיקונים_רפרנסים_1.html"
AZ_CHAR, AZ_LOC = "אז: דמויות ואביזרים", "אז: לוקיישנים"
NOW_CHAR, NOW_LOC = "היום: דמויות", "היום: לוקיישנים"

# מספר, קובץ, כותרת, קבוצה, מה ביקשנו, סטטוס, הערה שלי
ITEMS = [
    (1, "REF_frida_v1", "פרידה והתינוקת חיה", AZ_CHAR, "פרידה בת 30, מטפחת כחולה, שמלה ירוקה, המעיל האפור, נקודת חן מתחת לעין שמאל. חיה בת 3 חודשים.", "ok", "אישרת."),
    (2, "REF_props_v1", "אביזרים", AZ_CHAR, "התליון, המעיל מבחוץ ומבפנים עם הכיס הנסתר, טבעת הנישואין.", "ok", "אישרת."),
    (3, "REF_zalman_young_v1", "זלמן בגיל 35", AZ_CHAR, "זקן קצר, ידיים של צורף, וריאציה בחופשה מפלוגת העבודה.", "ok", "אישרת. בגרסת החופשה הוא חובש את הכובע הרגיל שלו ולא כובע רך בסגנון צבאי."),
    (4, "REF_wanda_v1", "ונדה בגיל 35", AZ_CHAR, "פנים רחבות, עיניים תכלת, מטפחת חומה, אפודה אפורה.", "ok", "אישרת."),
    (5, "REF_zofia_v1", "זופיה בגיל 40", AZ_CHAR, "רזה, תווים חדים, עיניים אפורות צרות, מטפחת שחורה.", "ok", "אישרת."),
    (6, "REF_rozi_v1", "רוזי והבן שלה", AZ_CHAR, "רוזי בת 35 עם נמשים ומטפחת חרדל. הבן בן 8, ג'ינג'י, ז'קט גדול מדי, חכת במבוק.", "ok", "הז'קט של הבן גדול עליו רק במעט."),
    (7, "REF_sarah_child_v1", "שרה בגיל 6 ואחותה של פרידה", AZ_CHAR, "שרה עם צמות, שמלה כחולה והתליון שלה. האחות דומה לפרידה, מטפחת אפורה ומעיל בלוי.", "ok", ""),
    (8, "REF_extras_az_v1", "דמויות רקע", AZ_CHAR, "הזקנה מהקרון, ז'נדרם, שומר אס־אס מהגב, שני אסירים, הזקן והבת.", "ok", "לבת של הזקן יש שיער גלוי מאחור, מתחת למטפחת."),
    (9, "LOC_kitchen_v1", "המטבח בהונגריה", AZ_LOC, "בוקר אביב חם, תנור עם אריחים, עריסה ליד החלון, מזוודה פתוחה, המעיל ליד הדלת.", "ok", ""),
    (10, "LOC_town_brickyard_v1", "הרחוב ומפעל הלבנים", AZ_LOC, "רחוב עם מרפסות ועצי שיטה ביום, סככות וערמות לבנים בלילה.", "ok", "ברקע של מפעל הלבנים יש ארובת מפעל. היא מתאימה למקום, אבל כדאי להחליט אם להשאיר אותה בסרט כזה."),
    (11, "LOC_car_v1", "הקרון מבפנים", AZ_LOC, "עץ כהה, פסי אור בין הקרשים, דלי בפינה, חלון מסורג.", "ok", ""),
    (12, "LOC_siding_v1", "המסילה הצדדית והכפר", AZ_LOC, "מסילה אחת בשדות, צפצפות, כפר בלי כנסייה, הרכבת פונה ימינה, חפצים לאורך הפסים.", "fix", "הירוק חזק מדי לחלק הזה, שאמור להיות אפור־כחול וחום מאובק. המראה גם ריאליסטי יותר משאר הדפים."),
    (13, "LOC_hut_v1", "הבקתה של ונדה", AZ_LOC, "חדר אחד, מנורת נפט, עריסה ריקה מכוסה בבד, קרש רופף מתחת לחלון.", "ok", "הבד מכסה רק חלק מהעריסה."),
    (14, "LOC_ramp_v1", "הרמפה בבירקנאו", AZ_LOC, "לילה, רמפה בין שתי מסילות, גדר, זרקורים, צריפים, ערמות מזוודות. בלי תאי גזים ובלי סמלים.", "ok", "פרשנות קולנועית של המקום, לא שחזור מדויק. חוטי התיל כמעט לא נראים."),
    (15, "REF_chaya_ages_v2", "חיה / אניה בכל הגילים", NOW_CHAR, "משמאל לימין: 6, 19, 35, 45, 57. אותן עיניים ואותה נקודת חן.", "fix", "זו גרסה שנייה, אחרי שביקשתי לבגר אותה. בגיל 57 היא עדיין נראית צעירה, בערך בת 45."),
    (16, "REF_zalman_old_v1", "זלמן בגיל 93", NOW_CHAR, "אותן עיניים, זקן לבן, כיפת קטיפה, חליפה כהה, וריאציה לחדר המיון.", "ok", "בגרסת המיון החליפה מאובקת, אבל הכיפה כמעט לא עקומה."),
    (17, "REF_wanda_zofia_old_v2", "ונדה בגיל 55 ו־80, זופיה בגיל 85", NOW_CHAR, "אותן נשים, מבוגרות יותר.", "ok", "זו גרסה שנייה. בראשונה זופיה נראתה צעירה מדי."),
    (18, "REF_david_v1", "דוד", NOW_CHAR, "בן 60, זקן אפור קצוץ, כיפה שחורה, משקפיים, חולצה תכלת.", "ok", ""),
    (19, "REF_bochurim_v1", "מנדי ויוסף", NOW_CHAR, "מנדי עגול ועליז עם זקן אדמדם. יוסף רזה עם זקן כהה ומשקפיים.", "ok", "הציצית נראית רק אצל מנדי."),
    (20, "REF_sarah_freidi_v1", "שרה בגיל 63 ופריידי בגיל 14", NOW_CHAR, "שרה עם פאה אפורה כהה וצוואר בלי תכשיט. פריידי עם התליון ותחבושת על האמה.", "ok", ""),
    (21, "LOC_krakow_v1", "הדירה בקרקוב ומחלקת הילדים", NOW_LOC, "דירה מ־1989 עם רדיו, טלפון ומכונת תפירה. מחלקה משנות השבעים.", "ok", ""),
    (22, "LOC_vienna_770_v1", "הכיכר בווינה ו־770 בלילה", NOW_LOC, "כיכר עם מזרקה ושולחן תפילין. 770 מבחוץ עם חלון עליון אחד מואר.", "ok", "החזית של 770 היא לפי תיאור, לא העתק מדויק. כדאי שתשווה לתמונה אמיתית."),
    (23, "LOC_jerusalem_v1", "הדירה בירושלים והצומת", NOW_LOC, "דירת אבן עם ארון ספרים. צומת במרכז העיר ביום קיץ רגיל.", "ok", "ביקשתי צומת כללי, בלי לציין רחובות, ויום רגיל לפני האירוע."),
    (24, "LOC_hospital_shabbat_v1", "חדר הטראומה ושולחן השבת", NOW_LOC, "חדר טראומה נקי עם מוניטורים. שולחן שבת עם פמוטים, חלות וגביע.", "ok", "@24"),
]
AUDIO = [17, 71, 75]

CSS = """
:root{--bg:#f4f2ee;--card:#fff;--ink:#23211d;--mut:#6d675d;--line:#dcd7cd;--accent:#0f6d6a;--ok:#2d7a4b;--fix:#9a6206;--rep:#b23a2e;--okb:#e3f1e8;--fixb:#f9eed8;--repb:#f8e3df}
@media (prefers-color-scheme:dark){:root{--bg:#191816;--card:#24221f;--ink:#efece6;--mut:#a9a297;--line:#3b3833;--accent:#4fc0ba;--ok:#6cc28f;--fix:#e2ad4f;--rep:#ee8275;--okb:#20352a;--fixb:#3a2f19;--repb:#3f2420}.btn{color:#10201f!important}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Segoe UI",Arial,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:20px 16px 60px}h1{font-size:26px;margin:0 0 4px}h2{font-size:19px;margin:28px 0 10px}
.sub{color:var(--mut);margin:0 0 14px}.panel,.shot{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-bottom:12px}
.bar{position:sticky;top:0;z-index:2;background:var(--bg);padding:8px 0}.counts{display:flex;gap:8px;margin-bottom:8px}
.counts button{flex:1;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:8px;padding:5px;cursor:pointer;font:inherit;font-size:14px}
.counts b{display:block;font-size:19px;line-height:1.1}.counts .on{outline:2px solid var(--accent)}
.actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.btn{border:1px solid var(--accent);background:var(--accent);color:#fff;border-radius:7px;padding:8px 14px;font:inherit;cursor:pointer}
.btn.ghost{background:transparent;color:var(--accent)!important}.saved{color:var(--mut);font-size:13px}
.shot{border-inline-start:5px solid var(--line)}.shot.ok{border-inline-start-color:var(--ok)}.shot.fix{border-inline-start-color:var(--fix)}.shot.replace{border-inline-start-color:var(--rep)}
.head{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap}.num{font-size:22px;font-weight:800}.ttl{font-weight:700}.meta{color:var(--mut);font-size:13px;direction:ltr}
.body{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:14px;margin-top:8px}.fr{width:100%;display:block;border-radius:6px;cursor:zoom-in}
.mine{background:var(--fixb);border-radius:7px;padding:7px 10px;font-size:14.5px;margin:0 0 8px}.ask{font-size:14.5px;color:var(--mut);margin:6px 0 0}
.seg{display:flex;gap:6px;margin-bottom:8px}.seg label{flex:1;text-align:center;border:1px solid var(--line);border-radius:7px;padding:8px 4px;cursor:pointer;font-size:14.5px}
.seg input{position:absolute;opacity:0}.seg label:has(input:focus-visible){outline:2px solid var(--accent)}
.seg .ok.on{background:var(--okb);border-color:var(--ok);color:var(--ok);font-weight:700}.seg .fix.on{background:var(--fixb);border-color:var(--fix);color:var(--fix);font-weight:700}.seg .replace.on{background:var(--repb);border-color:var(--rep);color:var(--rep);font-weight:700}
.flags{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:14px;margin-bottom:8px}textarea{width:100%;min-height:84px;border:1px solid var(--line);border-radius:7px;padding:8px;font:inherit;background:var(--bg);color:var(--ink);resize:vertical}
audio{width:100%}#big{position:fixed;inset:0;background:#000d;display:none;z-index:9;overflow:auto;cursor:zoom-out}#big img{display:block;margin:auto;max-width:none;width:max(100%,1100px)}
#outbox{display:none;margin-top:10px}#outbox textarea{min-height:220px}
@media (max-width:820px){.body{grid-template-columns:minmax(0,1fr)}}
"""

JS = r"""
const KEY='hasharsheret_refs_1';
const FLAGS=['גיל / פנים','דמות לא עקבית','כיסוי ראש / לבוש','אביזר','צבע / תאורה','סגנון','סמל / טקסט','פרט היסטורי'];
const LABEL={ok:'תקין',fix:'תיקון',replace:'ליצור מחדש'},NL='\n';
let state={};try{state=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
const get=d=>state[d.id]||{status:d.status,flags:[],note:''};
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const $=i=>document.getElementById(i);let filter='all';
function save(){try{localStorage.setItem(KEY,JSON.stringify(state));$('saved').textContent='נשמר'}catch(e){$('saved').textContent='אין שמירה אוטומטית כאן: שלח או הורד לפני שסוגרים'}}
function render(){const list=$('list');list.innerHTML='';let last='';
 DATA.forEach(d=>{const s=get(d);if(filter!=='all'&&s.status!==filter)return;
  if(d.group!==last){const h=document.createElement('h2');h.textContent=d.group;list.appendChild(h);last=d.group}
  const c=document.createElement('section');c.className='shot '+s.status;
  c.innerHTML=`<div class="head"><span class="num">${d.num}</span><span class="ttl">${esc(d.title)}</span><span class="meta">${d.file}</span></div>
  <div class="body"><div>${d.img?`<img class="fr" src="${d.img}" alt="${esc(d.title)}">`:`<audio controls src="${d.audio}"></audio>`}<p class="ask">${esc(d.ask)}</p></div>
  <div>${d.mine?`<p class="mine"><b>שים לב:</b> ${esc(d.mine)}</p>`:''}<div class="seg">${['ok','fix','replace'].map(k=>`<label class="${k} ${s.status===k?'on':''}"><input type="radio" name="s${d.id}" value="${k}" ${s.status===k?'checked':''}>${LABEL[k]}</label>`).join('')}</div>
  ${d.img?`<div class="flags">${FLAGS.map(f=>`<label><input type="checkbox" value="${f}" ${s.flags.includes(f)?'checked':''}> ${f}</label>`).join('')}</div>`:''}
  <textarea aria-label="הערה" placeholder="מה לתקן?">${esc(s.note)}</textarea></div></div>`;
  const up=f=>{const x=get(d);f(x);state[d.id]=x;save()};
  c.querySelectorAll('.seg input').forEach(i=>i.onchange=()=>{up(x=>x.status=i.value);c.className='shot '+i.value;c.querySelectorAll('.seg label').forEach(l=>l.classList.toggle('on',l.querySelector('input').checked));counts()});
  c.querySelectorAll('.flags input').forEach(i=>i.onchange=()=>up(x=>x.flags=[...c.querySelectorAll('.flags input:checked')].map(e=>e.value)));
  c.querySelector('textarea').oninput=e=>up(x=>x.note=e.target.value);
  const im=c.querySelector('img');if(im)im.onclick=()=>{$('big').firstChild.src=d.img;$('big').style.display='block'};
  list.appendChild(c)})}
function counts(){const n={all:DATA.length,ok:0,fix:0,replace:0};DATA.forEach(d=>n[get(d).status]++);const names={all:'הכול',replace:LABEL.replace,fix:LABEL.fix,ok:LABEL.ok};$('counts').innerHTML='';
 ['all','replace','fix','ok'].forEach(k=>{const b=document.createElement('button');b.className=filter===k?'on':'';b.innerHTML=`<b>${n[k]}</b>${names[k]}`;b.onclick=()=>{filter=k;counts();render()};$('counts').appendChild(b)})}
function asText(){let t='טופס תיקונים: השרשרת, דפי רפרנס סבב 1'+NL+NL;if(state.general)t+='הערות כלליות: '+state.general+NL+NL;
 DATA.forEach(d=>{const s=get(d);t+=`${d.num} ${d.title} (${d.file}) [${LABEL[s.status]}]`+(s.flags.length?' ('+s.flags.join(', ')+')':'')+(s.note?': '+s.note:(s.status==='fix'&&d.mine?': לתקן לפי ההערה בטופס: '+d.mine:''))+NL});return t}
function show(){$('outbox').style.display='block';$('out').value=asText();$('out').focus();$('out').select()}
$('gn').value=state.general||'';$('gn').oninput=()=>{state.general=$('gn').value;save()};
$('dl').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([asText()],{type:'text/plain;charset=utf-8'}));a.download='טופס_תיקונים_רפרנסים_1_מלא.txt';a.click()};
$('cp').onclick=async()=>{show();try{await navigator.clipboard.writeText(asText());$('saved').textContent='הועתק'}catch(e){$('saved').textContent='סמן את הטקסט למטה והעתק'}};
$('big').onclick=()=>$('big').style.display='none';document.onkeydown=e=>{if(e.key==='Escape')$('big').style.display='none'};
counts();render();
"""


def ff(args):
    return subprocess.run(["ffmpeg", "-v", "error", *args, "-"], check=True, capture_output=True).stdout


def uri(mime, data):
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def main(note24="גרסה שנייה: הסרתי מהחלון צריחונים ומגדל, וכיסיתי את החלות עד הסוף."):
    data = []
    for num, file, title, group, ask, status, mine in ITEMS:
        src = ROOT / "refs" / f"{file}.png"
        jpg = ff(["-i", str(src), "-vf", "scale=1400:-2", "-q:v", "4", "-f", "mjpeg"])
        data.append(dict(id=f"r{num}", num=num, file=file, title=title, group=group, ask=ask, status=status,
                         mine=note24 if mine == "@24" else mine, img=uri("image/jpeg", jpg)))
    lines = [l.strip() for l in (ROOT / "script.txt").read_text(encoding="utf-8").splitlines()]
    lines = [l for l in lines if l and not l.startswith("#")]
    assert len(lines) == 218, len(lines)
    for n in AUDIO:
        wav = next(p for p in (ROOT / "audio_lines").glob("line_*.wav") if int(p.stem.split("_")[1]) == n)
        mp3 = ff(["-i", str(wav), "-ac", "1", "-b:a", "64k", "-f", "mp3"])
        data.append(dict(id=f"a{n}", num="♪", file=wav.stem, title=f"שורה {n}", group="הגייה לבדיקה באוזן: השם \"פרידה\"",
                         ask=lines[n - 1], status="ok", mine="בתמלול השם נשמע כמו \"פרדה\" או \"פריידה\". לא האזנתי. אם זה נשמע לא טוב, אקליט שוב עם ניקוד.",
                         audio=uri("audio/mpeg", mp3)))
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = f"""<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>טופס תיקונים: השרשרת, דפי רפרנס</title><style>{CSS}</style></head><body><div class="wrap">
<h1>טופס תיקונים: השרשרת, דפי רפרנס</h1>
<p class="sub">24 דפים ושלוש שורות קול. כל כרטיס מסומן לפי הבדיקה שלי, ואתה משנה מה שצריך. לחיצה על תמונה מגדילה אותה. בסיום: העתקה והדבקה אצלי בשיחה, או הורדת קובץ.</p>
<div class="bar"><div class="counts" id="counts"></div><div class="actions"><button class="btn" id="cp">העתקת התיקונים</button><button class="btn ghost" id="dl">הורדת קובץ</button><span class="saved" id="saved" role="status"></span></div></div>
<div id="outbox" class="panel"><textarea id="out" readonly aria-label="הטקסט להעתקה"></textarea></div>
<div class="panel"><b>הערות כלליות</b><textarea id="gn" aria-label="הערות כלליות" placeholder="הערה שלא שייכת לדף אחד"></textarea></div>
<div id="list"></div></div><div id="big"><img alt=""></div>
<script>const DATA={payload};{JS}</script></body></html>"""
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8", newline="\n")
    print(OUT.name, round(OUT.stat().st_size / 1e6, 1), "MB", len(data), "items")


if __name__ == "__main__":
    main()
