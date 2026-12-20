"""תצוגה מקומית של השולחן, עם מסד נתונים מדומה בזיכרון הדפדפן. לבדיקות בלבד.  python preview.py 8791"""
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SITE = Path(__file__).resolve().parents[3] / "פלטפורמה" / "אתר"
STUB = """<script>{const seed=SEED,K='desk',D=JSON.parse(localStorage[K]||'null')||{takes:seed},subs=[];
const snap=(id,d)=>({id,exists:!!d,data:()=>d&&structuredClone(d),metadata:{fromCache:false}}),fire=c=>subs.filter(s=>s.c===c).forEach(s=>setTimeout(()=>s.f(q(c)),30)),q=c=>({docs:Object.entries(D[c]||{}).map(([i,d])=>snap(i,d)),metadata:{fromCache:false}});
const doc=p=>{const[c,i]=p.split('/');return{id:i,set:async d=>{await new Promise(r=>setTimeout(r,80));(D[c]||={})[i]=JSON.parse(JSON.stringify(d));localStorage[K]=JSON.stringify(D);fire(c)},delete:async()=>{delete D[c]?.[i];localStorage[K]=JSON.stringify(D);fire(c)}}};
const col=c=>({limit:()=>col(c),doc:(i='t'+Math.random().toString(36).slice(2))=>doc(c+'/'+i),onSnapshot(f){subs.push({c,f});fire(c)}});window.DB=D;
window.claude={use:async n=>n==='db'?{doc,collection:col}:n==='assets'?{upload:async f=>({id:'x'})}:null}}</script>"""


class H(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] in ("/", "/index.html"):
            seed = (SITE.parent / "takes.json").read_text(encoding="utf-8")
            body = (SITE / "index.html").read_text(encoding="utf-8").replace("<script>", STUB.replace("SEED", seed) + "<script>", 1).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()


ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), partial(H, directory=str(SITE))).serve_forever()
