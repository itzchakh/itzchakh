# השרשרת: המשך עבודה בסשן במחשב (עם דפדפן)

אני יצחק. כתוב לי בעברית. ממשיכים מסשן ענן: https://claude.ai/code/session_017CSgD3XCbAX8eSmsSFFVfR
- **ריפו:** https://github.com/itzchakh/itzchakh · **ענף:** `claude/practical-dijkstra-546083` · **תיקייה:** `hasharsheret/`
- **בדרייב:** תיקיית "השרשרת" (כל הקבצים להדבקה)

## מה כבר מוכן
- `script_annotated.txt`: תסריט טיוטה 2 (הונגריה 1944, כ־39 דקות), כולל הערות בימוי. `script.txt`: 220 שורות להקלטה.
- `השרשרת_תוכנית_ותסריט_v2.docx`: ההחלטות, התחקיר, הזמנים והתסריט המלא (נבנה מ־`build_plan.py`).
- `voices.json`: 23 דוברים ב־Gemini TTS. `prep_tts_sessions.py` מייצר את `tts_sessions/` (37 סשנים) ואת `הקלטה_AI_Studio_השרשרת.txt`.
- `chatgpt/`: הנחיות לשני פרויקטים ב־ChatGPT ("אז" ו"היום"), `_common_bible.txt` משותף, ו־`reference_requests.txt` (24 דפי רפרנס לפי הסדר).

## החלטות נעולות
השם "השרשרת". סמלים נאציים קטנים מחוץ לפוקוס בלבד. הרופאה מקריאה את המכתב של הרבי. את הרבי לא מציגים. המעיל נלקח על מסילה צדדית ליד כפר, לא ברמפה. אין מגע בין גברים לנשים: זלמן נוגע בתליון, והאחיות מתחבקות.

## המשימה בסשן הזה (עם Claude in Chrome)
1. **AI Studio** (aistudio.google.com/generate-speech): להריץ את 37 הסשנים מתוך `הקלטה_AI_Studio_השרשרת.txt` (Single-speaker, הקול לפי הכותרת), ולשמור כ־`hasharsheret/downloads/01.wav` עד `37.wav`.
   אחר כך: `python3 production/split_sessions.py --in hasharsheret/downloads --out hasharsheret/audio_lines --sessions hasharsheret/tts_sessions/sessions.json --script hasharsheret/script.txt`
   ואז `skills/narration-to-timeline/scripts/make_timeline.py --script hasharsheret/script.txt --clips hasharsheret/audio_lines --out hasharsheret/timeline --lead 1 --gap 0.4 --act-gap 6`
2. **ChatGPT:** לפתוח שני פרויקטים: "השרשרת · אז" עם `chatgpt/project1_az_instructions.txt`, ו"השרשרת · היום" עם `chatgpt/project2_hayom_instructions.txt`. בשניהם להעלות את `_common_bible.txt`, ולהתחיל את דפי הרפרנס לפי `reference_requests.txt`, החל מפרידה.
3. בסוף: commit ו־push לענף.

## מצב אחרי הסשן במחשב (19.12.2026)
- **הקלטות:** 37 הסשנים הוקלטו ב־AI Studio (Gemini 3.8 Flash TTS, ההנחיה באנגלית בשדה Style) ושמורים ב־`downloads/`. ב־`audio_lines/` יש 218 שורות (זה כל `script.txt`; המספר 220 למעלה לא מדויק).
- **חיתוך:** `split_sessions.py` חותך לפי אורך בלבד, והחליף שורות ב־13 סשנים אף שהדפיס ALL GOOD. הם נחתכו מחדש עם `production/recut_by_words.py` (תמלול מקומי). מי שמריץ שוב את `split_sessions.py` צריך להריץ אחריו: `python production/recut_by_words.py --in hasharsheret/downloads --out hasharsheret/audio_lines --sessions hasharsheret/tts_sessions/sessions.json --script hasharsheret/script.txt 3 6 7 9 20 23 24 25 26 27 31 35 36`
- **ציר זמן:** `timeline/`, 19:17 דקות דיבור רצוף (63% דיאלוג), לפני שוטים שקטים. הקובץ `narration_master.wav` גדול מדי ל־GitHub, ולכן בריפו יש `narration_master.flac` זהה.
- **ChatGPT:** שני הפרויקטים פתוחים עם ההנחיות ו־`_common_bible.txt`.
- **רפרנסים:** כל 24 הדפים ב־`refs/`. בטופס סבב 1 המשתמש אישר 22 דפים. דף 12 (`LOC_siding_v2`) ודף 15 (`REF_chaya_ages_v3`) תוקנו לפי הערותיו ו**ממתינים לאישור שלו**. תמיד להשתמש בגרסה האחרונה של כל דף.
- **הקלטות:** שורות 17, 71, 75 הוקלטו מחדש לבקשת המשתמש (השם נשמע "פרדה"). אותה טעות נמצאה ותוקנה גם ב־80, 85, 214. בהקלטות חדשות לכתוב פְרִידָה עם ניקוד, ולהוסיף לסגנון: The name is pronounced FREE-dah. המקור ב־`downloads/retakes/`; מי שחותך שוב את כל הסשנים ידרוס את שש השורות האלה, אז להחזיר אותן אחר כך.
- **מנות 1 ו־2:** כל התמונות (12 + 11) ב־`grok/frames/01-*`, ממתינות לאישור המשתמש. ChatGPT יודע ליצור 5–7 פריימים בבקשה אחת. לכתוב תמיד "late spring, no snow" בסצנות הקרון.
- **מנות גרוק:** `grok/forms/` הוא טופס לכל מנה: עד 14 תמונות, פרומפט מאסטר, וכרטיס לכל סצנה ושוט. לכל שוט פריים פותח ופריים סוגר, והסוגר הוא לפעמים הפותח של שוט אחר. התוכן ב־`grok/chapters/*.txt` (קובץ לפרק), הדמויות ב־`grok/cast.txt`. אחרי שינוי או אחרי שמירת תמונות ב־`grok/frames/` (בשמות כמו `01-03_first.png`): `python -X utf8 hasharsheret/grok/build.py [מספרי מנות]`.
- **פתיחה:** מנה 00 (`chapters/ch00.txt`), הרכבת נוסעת ונעצרת. מנה נפרדת כדי שהמספור של שאר המנות לא יזוז.
- **סרטונים מגרוק:** נשמרים ליד המאגר, ב־`סרטונים_גרוק/מנה_NN/`, בכל שם. `build.py NN` מזהה לבד לאיזה שוט כל סרטון שייך ובונה טופס עם נגן ב־`בקרת_איכות/` (מחוץ ל־git). `clip_text.py` מתמלל את הדיבור, ואחריו מריצים שוב `build.py`.
- **לקח ממנה 2:** פריים פותח של שוט אחר יכול לשמש סוגר רק אם גם הרקע זהה. ב־01-11 הרקע היה שונה, וגרוק הסיע את הרכבת.
- **שינוי בימוי שלי שמחכה לאישור:** בפרק 2 (שוט 02-08) השומר לא מושך את פרידה בצווארון, כי זה מגע בין גבר לאישה. הנשים בקרון דוחקות אותה פנימה.
- **תיקון ידני אחד:** ב־`downloads/35.wav`, שורה 196 היא 29.06–32.44 ושורה 197 היא 33.10–33.81 (הסקריפט מצרף את ה"הא" לשורה 197).

## שולחן בקרת האיכות (20.12.2026)
- הדף הפרטי: https://claude.ai/artifact/XMShtruejAv1W8AuxgwG9R (slug `f5cce063-250c-4018-b2f2-73e62c4dc2c4`). ההחלטות נשמרות במסד של הדף: `shots`, `takes`, `batches`, `settings`; קוראים אותן עם `db_list`.
- **סדר הסרט ומספר המנה נפרדים.** הסרט הוא עץ: פרק, סצנה, שוט, טייקים. לכל שוט מקום משלו (`scene` + `pos`) וניתן להזיז אותו. מנה היא מספר רץ של עבודה (הבאה: 47), כולל מנות תיקונים והשלמות, ורק מסומנת על השוט.
- שוט חדש מקבל מזהה `N01`, `N02` וכו'. תמונות שלו נשמרות כ־`frames/N01_first.png`.
- קוד: `studio/index.html`, `studio/export.py` (בונה את `פלטפורמה/אתר`), `studio/preview.py` (בדיקה מקומית). אחרי ייצוא מעלים את הקבצים ששונו, וטייקים חדשים מ־`takes.json` נרשמים ב־`db_write`.
- סדר והזזות שנעשו בשולחן עוד לא חוזרים אוטומטית ל־`chapters/` ולציר הזמן.

## גרסה גסה (20.12.2026)
- `python -X utf8 repo/hasharsheret/studio/cut.py <פלט.mp4> <תיקייה זמנית>` מחבר את הסרטונים המוכנים לפי `studio/cut.txt` (כניסה, יציאה, חיתוך, צבע, קול). הפלט נשמר ב־`גרסאות_גסות/`.
- v1: פרקים 00 ו־01, 17 סרטונים, 91 שניות. הדיאלוגים בקול של גרוק, הקריינות (L006) שלנו.
- חורים ברצף שרק שוט חדש יסגור: (1) השומר דורש את הדלי, והדלי נראה בקרון (בין 01-03 ל־01-04); (2) פרידה לוקחת את הדלי (אחרי 01-07); (3) שוט רחב שבו רואים יחד את פרידה, שתי הנשים והשומר (בין 01-08 ל־01-09).
- עקיפות זמניות בעריכה: ב־01-11 הרכבת נוסעת ולכן מוצגת רק תחילתו; ב־01-12 השומר צץ ולכן התמונה חתוכה; 01-05 ו־01-07 קוררו בצבע.
