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
