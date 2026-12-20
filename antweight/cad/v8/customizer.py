# Interfaccia tipo Customizer per il modello v8.
# Avvio:  python3 customizer.py      poi apri http://localhost:8765
# - ogni misura ha cursore + casella; "Salva" scrive params.json
# - "Salva e rigenera" ricostruisce il modello: pesi, prestazioni e tavole in out/
# - "Salva come..." crea un preset in presets/<nome>.json, che si può ricaricare
import sys, os, json, subprocess, webbrowser, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import schema

OUT = os.path.join(HERE, "out"); PRE = os.path.join(HERE, "presets")
os.makedirs(OUT, exist_ok=True); os.makedirs(PRE, exist_ok=True)
LOCK = threading.Lock()

def form_html():
    vals = schema.load(); h = []
    for grp, items in schema.SCHEMA:
        h.append(f'<details open><summary>{grp}</summary>')
        for k, lab, d, mn, mx, st, un in items:
            v = vals[k]
            if isinstance(d, str):
                opts = "".join(f'<option {"selected" if o == v else ""}>{o}</option>' for o in ("Ti", "Al"))
                h.append(f'<label>{lab}<select name="{k}">{opts}</select></label>')
            else:
                h.append(f'<label title="{k}">{lab} <span class="u">{un}</span>'
                         f'<div class="row"><input type="range" min="{mn}" max="{mx}" step="{st}" value="{v}" data-k="{k}">'
                         f'<input type="number" name="{k}" min="{mn}" max="{mx}" step="{st}" value="{v}"></div></label>')
        h.append('</details>')
    return "".join(h)

PAGE = """<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><title>Antweight v8 — customizer</title>
<style>
body{margin:0;font:13px system-ui,sans-serif;display:flex;height:100vh;color:#111}
#side{width:360px;overflow:auto;border-right:1px solid #ccc;padding:10px 12px;box-sizing:border-box;background:#fafafa}
#main{flex:1;display:flex;flex-direction:column;min-width:0}
summary{font-weight:600;margin:8px 0 4px;cursor:pointer}
label{display:block;margin:4px 0 8px}
.row{display:flex;gap:6px;align-items:center}.row input[type=range]{flex:1}.row input[type=number]{width:70px}
.u{color:#777;font-size:11px}
#bar{padding:8px 12px;border-bottom:1px solid #ccc;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
button{padding:5px 10px;cursor:pointer}
#sum{padding:6px 12px;border-bottom:1px solid #eee;font-variant-numeric:tabular-nums}
.ok{color:#0a6b2d;font-weight:600}.ko{color:#b00020;font-weight:600}
#tabs button.on{background:#222;color:#fff}
#view{flex:1;overflow:auto;background:#fff;text-align:center}#view img{max-width:100%;height:auto}
#busy{display:none;color:#b35c00}
</style></head><body>
<div id="side"><form id="f">%FORM%</form></div>
<div id="main">
 <div id="bar">
  <button onclick="save(false)">Salva</button><button onclick="save(true)"><b>Salva e rigenera</b></button>
  <button onclick="saveAs()">Salva come…</button>
  <select id="pre" onchange="loadPreset(this.value)"><option value="">preset…</option></select>
  <span id="busy">rigenero il modello (circa 15 s)…</span><span id="msg"></span>
 </div>
 <div id="sum"></div>
 <div id="bar" id2="tabs"><span id="tabs"></span></div>
 <div id="view"><img id="img"></div>
</div>
<script>
const f=document.getElementById('f');
f.querySelectorAll('input[type=range]').forEach(r=>{const n=f.querySelector(`input[name="${r.dataset.k}"]`);
 r.oninput=()=>n.value=r.value; n.oninput=()=>r.value=n.value;});
function vals(){const o={};new FormData(f).forEach((v,k)=>o[k]=v);return o}
let cur='tav1';
function tabs(){const t=document.getElementById('tabs');t.innerHTML='';
 [['tav1','Assieme'],['tav2','Interno'],['tav3','Drum'],['tav4','Telaio e scocca'],['tav5','Pesi e prestazioni']].forEach(([k,l])=>{
  const b=document.createElement('button');b.textContent=l;b.className=k==cur?'on':'';b.onclick=()=>{cur=k;tabs();show()};t.appendChild(b)})}
function show(){document.getElementById('img').src='/out/'+cur+'.svg?t='+Date.now()}
function summary(r){if(!r||!r.tot){document.getElementById('sum').textContent='Nessun risultato: premi "Salva e rigenera".';return}
 const m=r.margine, c=m>=0?'ok':'ko';
 document.getElementById('sum').innerHTML=`Peso <b>${r.tot.toFixed(1)} g</b> (disegnati ${r.tot_mod.toFixed(1)} + comprati ${r.tot_b.toFixed(1)}) · `+
 `margine <span class="${c}">${m.toFixed(1)} g</span> · ${r.v_kmh.toFixed(0)} km/h · ${r.E.toFixed(0)} J (${r.Eu.toFixed(0)} J utili) · `+
 `giri ${Math.round(r.rpm)} / limite ${r.rpm_lim} <span class="${r.rpm<=r.rpm_lim?'ok':'ko'}">${r.rpm<=r.rpm_lim?'ok':'oltre il limite!'}</span> · `+
 `ingombro ${r.ingombro.map(v=>v.toFixed(0)).join(' x ')} mm`}
async function save(build){const msg=document.getElementById('msg');msg.textContent='';
 if(build)document.getElementById('busy').style.display='inline';
 const r=await fetch(build?'/build':'/save',{method:'POST',body:JSON.stringify(vals())});const j=await r.json();
 document.getElementById('busy').style.display='none';
 if(j.error){msg.innerHTML='<span class="ko">'+j.error+'</span>';return}
 msg.textContent=build?'rigenerato':'salvato in params.json'; if(build){summary(j.report);show()}}
async function saveAs(){const n=prompt('Nome del preset');if(!n)return;
 await fetch('/preset/'+encodeURIComponent(n),{method:'POST',body:JSON.stringify(vals())});presets()}
async function presets(){const j=await (await fetch('/presets')).json();const s=document.getElementById('pre');
 s.innerHTML='<option value="">preset…</option>'+j.map(n=>`<option>${n}</option>`).join('')}
async function loadPreset(n){if(!n)return;const j=await (await fetch('/preset/'+encodeURIComponent(n))).json();
 for(const[k,v]of Object.entries(j)){const e=f.querySelector(`[name="${k}"]`);if(e){e.value=v;const r=f.querySelector(`input[data-k="${k}"]`);if(r)r.value=v}}
 document.getElementById('msg').textContent='preset caricato: premi Salva e rigenera'}
tabs();presets();fetch('/out/report.json').then(r=>r.ok?r.json():null).then(summary).catch(()=>summary(null));show();
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, ctype="application/json"):
        b = body if isinstance(body, bytes) else body.encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def body(self):
        n = int(self.headers.get("Content-Length", 0)); return json.loads(self.rfile.read(n) or b"{}")
    def do_GET(self):
        u = unquote(urlparse(self.path).path)
        if u == "/": return self.send(200, PAGE.replace("%FORM%", form_html()), "text/html; charset=utf-8")
        if u.startswith("/out/"):
            fn = os.path.join(OUT, os.path.basename(u))
            if os.path.exists(fn):
                ct = "image/svg+xml" if fn.endswith(".svg") else "application/json"
                return self.send(200, open(fn, "rb").read(), ct)
            return self.send(404, "{}")
        if u == "/presets":
            return self.send(200, json.dumps(sorted(x[:-5] for x in os.listdir(PRE) if x.endswith(".json"))))
        if u.startswith("/preset/"):
            fn = os.path.join(PRE, os.path.basename(u[8:]) + ".json")
            return self.send(200, open(fn).read() if os.path.exists(fn) else "{}")
        self.send(404, "{}")
    def do_POST(self):
        u = unquote(urlparse(self.path).path)
        if u.startswith("/preset/"):
            schema.save(self.body(), os.path.join(PRE, os.path.basename(u[8:]) + ".json")); return self.send(200, "{}")
        if u in ("/save", "/build"):
            schema.save(self.body())
            if u == "/save": return self.send(200, "{}")
            with LOCK:
                r = subprocess.run([sys.executable, os.path.join(HERE, "sheets.py"), OUT], capture_output=True, text=True)
            if r.returncode != 0:
                return self.send(200, json.dumps({"error": "il modello non si costruisce con questi valori: " + (r.stderr.strip().splitlines() or ["?"])[-1]}))
            return self.send(200, json.dumps({"report": json.load(open(os.path.join(OUT, "report.json")))}))
        self.send(404, "{}")

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    print(f"Customizer su http://localhost:{port}  (Ctrl+C per chiudere)")
    if "--no-browser" not in sys.argv: threading.Timer(0.8, lambda: webbrowser.open(f"http://localhost:{port}")).start()
    srv.serve_forever()
