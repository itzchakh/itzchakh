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
- **ציר זמן:** `timeline/`, 19:13 דקות דיבור רצוף (64% דיאלוג), לפני שוטים שקטים. הקובץ `narration_master.wav` גדול מדי ל־GitHub, ולכן בריפו יש `narration_master.flac` זהה.
- **ChatGPT:** שני הפרויקטים פתוחים עם ההנחיות ו־`_common_bible.txt`.
- **רפרנסים:** חמשת דפי הליבה (★) ב־`refs/` **אושרו** והועלו למקורות של שני הפרויקטים. דף 6 (`REF_rozi_v1.png`) נוצר ו**ממתין לאישור**. הבא בתור: דף 7 ב־`reference_requests.txt`.
- **תיקון ידני אחד:** ב־`downloads/35.wav`, שורה 196 היא 29.06–32.44 ושורה 197 היא 33.10–33.81 (הסקריפט מצרף את ה"הא" לשורה 197).
