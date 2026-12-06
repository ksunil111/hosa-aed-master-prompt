"""Agent Control - local app to start, stop and watch this repo's AI agents.

Run from anywhere:  python scripts/agent_control.py
Opens http://127.0.0.1:8798 in your browser. Python 3 standard library only.
Needs: gh (signed in), claude and/or copilot CLIs on PATH.
"""
import json
import os
import signal
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 8798
REPO_DIR = Path(__file__).resolve().parent.parent
STATE_DIR = REPO_DIR / ".agent-control"          # local only, gitignored
LOG_DIR = STATE_DIR / "logs"
CONFIG = STATE_DIR / "config.json"
REPO = "ksunil111/hosa-aed-master-prompt"
TOOLS = ("claude", "copilot")
EXTRA_LABELS = ("research", "data", "ml", "poster", "bench", "competition")
WIN = os.name == "nt"

LOG_DIR.mkdir(parents=True, exist_ok=True)
procs = {}            # tool -> {"proc": Popen, "mode": "loop"|"once", "started": ts}
lock = threading.Lock()
board_cache = {"ts": 0, "data": None}


def load_config():
    if CONFIG.exists():
        try:
            return json.loads(CONFIG.read_text(encoding="utf-8"))
        except ValueError:
            pass
    return {"slot": "p1", "minutes": 10}


def save_config(cfg):
    CONFIG.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def agent_cmd(slot, tool, minutes, once):
    if WIN:
        cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
               str(REPO_DIR / "scripts" / "agent-loop.ps1"),
               "-Slot", slot, "-Tool", tool, "-Minutes", str(minutes)]
        if once:
            cmd.append("-Once")
    else:
        cmd = ["bash", str(REPO_DIR / "scripts" / "agent-loop.sh"), slot, tool, str(minutes)]
        if once:
            cmd.append("once")
    return cmd


def is_running(tool):
    p = procs.get(tool)
    return bool(p and p["proc"].poll() is None)


def start(tool, once=False):
    with lock:
        if is_running(tool):
            return "already running"
        cfg = load_config()
        log = open(LOG_DIR / f"{tool}.log", "a", encoding="utf-8", errors="replace")
        log.write(f"\n##### {'RUN ONCE' if once else 'LOOP START'} {time.strftime('%Y-%m-%d %H:%M:%S')} #####\n")
        log.flush()
        kw = {}
        if WIN:
            kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
        else:
            kw["start_new_session"] = True
        proc = subprocess.Popen(agent_cmd(cfg["slot"], tool, cfg["minutes"], once),
                                cwd=REPO_DIR, stdout=log, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, **kw)
        procs[tool] = {"proc": proc, "mode": "once" if once else "loop", "started": time.time()}
        return "started"


def stop(tool):
    with lock:
        p = procs.get(tool)
        if not p or p["proc"].poll() is not None:
            return "not running"
        pid = p["proc"].pid
        if WIN:
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
        else:
            try:
                os.killpg(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        with open(LOG_DIR / f"{tool}.log", "a", encoding="utf-8") as f:
            f.write(f"\n##### STOPPED {time.strftime('%Y-%m-%d %H:%M:%S')} #####\n")
        return "stopped"


def tail(tool, n=60):
    f = LOG_DIR / f"{tool}.log"
    if not f.exists():
        return ""
    lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
    return "\n".join(lines[-n:])


def gh_json(args):
    r = subprocess.run(["gh", *args, "-R", REPO], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=30)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or "gh failed")
    return json.loads(r.stdout or "null")


def board():
    if board_cache["data"] and time.time() - board_cache["ts"] < 30:
        return board_cache["data"]
    try:
        data = {
            "issues": gh_json(["issue", "list", "--state", "open", "-L", "30",
                               "--json", "number,title,labels,assignees,updatedAt"]),
            "prs": gh_json(["pr", "list", "--state", "open", "-L", "20",
                            "--json", "number,title,headRefName,labels,updatedAt"]),
            "status": (gh_json(["issue", "view", "6", "--json", "comments"]) or {}).get("comments", [])[-12:],
            "error": None,
        }
    except Exception as e:  # show the error in the UI instead of crashing
        data = {"issues": [], "prs": [], "status": [], "error": str(e)}
    board_cache.update(ts=time.time(), data=data)
    return data


def state():
    cfg = load_config()
    agents = {}
    for t in TOOLS:
        p = procs.get(t)
        agents[t] = {
            "running": is_running(t),
            "mode": p["mode"] if p else None,
            "started": p["started"] if p else None,
            "log": tail(t),
        }
    return {"config": cfg, "agents": agents, "repo": REPO}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        b = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE, "text/html; charset=utf-8")
        elif self.path == "/api/state":
            self.send(200, json.dumps(state()))
        elif self.path == "/api/board":
            self.send(200, json.dumps(board()))
        else:
            self.send(404, "{}")

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        act, tool = body.get("action"), body.get("tool")
        tools = TOOLS if tool == "all" else (tool,) if tool in TOOLS else ()
        msg = {}
        if self.path == "/api/agent" and tools:
            for t in tools:
                msg[t] = {"start": lambda: start(t), "once": lambda: start(t, True),
                          "stop": lambda: stop(t)}.get(act, lambda: "bad action")()
        elif self.path == "/api/config":
            cfg = load_config()
            if body.get("slot") in ("p1", "p2", "p3"):
                cfg["slot"] = body["slot"]
            if str(body.get("minutes", "")).isdigit():
                cfg["minutes"] = max(1, min(240, int(body["minutes"])))
            save_config(cfg)
            msg = cfg
        elif self.path == "/api/task":
            title = (body.get("title") or "").strip()
            if not title:
                msg = {"error": "title required"}
            else:
                labels = ["todo"] + [l for l in body.get("labels", []) if l in EXTRA_LABELS]
                args = ["gh", "issue", "create", "-R", REPO, "-t", title, "-b",
                        (body.get("body") or "").strip() or "Created from Agent Control."]
                for l in labels:
                    args += ["-l", l]
                r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
                msg = {"url": r.stdout.strip()} if r.returncode == 0 else {"error": r.stderr.strip()}
                board_cache["ts"] = 0
        elif self.path == "/api/refresh":
            board_cache["ts"] = 0
        self.send(200, json.dumps(msg))


PAGE = r"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Agent Control</title>
<style>
:root{--bg:#0b0f0c;--panel:#111814;--line:#1f2b24;--fg:#cfe8d6;--dim:#6f8a78;--acc:#3ddc84;--warn:#f0b429;--bad:#ff5c5c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.45 ui-monospace,Consolas,monospace}
header{display:flex;gap:16px;align-items:center;padding:14px 20px;border-bottom:1px solid var(--line);flex-wrap:wrap}
h1{font-size:16px;margin:0;color:var(--acc)}h2{font-size:13px;margin:0 0 10px;color:var(--dim);text-transform:uppercase;letter-spacing:.08em}
main{display:grid;grid-template-columns:1fr 1fr;gap:14px;padding:14px 20px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:14px;min-width:0}
.wide{grid-column:1/-1}
button{background:#17221c;color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:7px 12px;font:inherit;cursor:pointer}
button:hover{border-color:var(--acc)}button.go{border-color:var(--acc);color:var(--acc)}button.stop{border-color:var(--bad);color:var(--bad)}
select,input{background:#0e1511;color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:6px;font:inherit;width:70px}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.dot{width:10px;height:10px;border-radius:50%;background:#444;display:inline-block}.on{background:var(--acc);box-shadow:0 0 8px var(--acc)}
pre{background:#070a08;border:1px solid var(--line);border-radius:6px;padding:10px;height:260px;overflow:auto;white-space:pre-wrap;margin:10px 0 0;font-size:12px}
ul{list-style:none;margin:0;padding:0}li{padding:6px 0;border-bottom:1px solid var(--line)}li:last-child{border:0}
a{color:var(--fg);text-decoration:none}a:hover{color:var(--acc)}
.lbl{font-size:11px;padding:1px 6px;border-radius:10px;border:1px solid var(--line);color:var(--dim);margin-left:4px}
.lbl.todo{color:var(--acc)}.lbl.in-progress{color:var(--warn)}.lbl.needs-review{color:#6cb6ff}
.dim{color:var(--dim)}.err{color:var(--bad)}
@media(max-width:800px){main{grid-template-columns:1fr}}
</style></head><body>
<header>
 <h1>// AGENT CONTROL</h1>
 <span class="dim" id="repo"></span>
 <div class="row">Slot <select id="slot"><option>p1</option><option>p2</option><option>p3</option></select>
  Every <input id="minutes" type="number" min="1" max="240"> min
  <button onclick="saveCfg()">Save</button></div>
 <div class="row" style="margin-left:auto">
  <button class="go" onclick="act('all','start')">Start all</button>
  <button class="stop" onclick="act('all','stop')">Stop all</button></div>
</header>
<main>
 <section class="card" id="claude"></section>
 <section class="card" id="copilot"></section>
 <section class="card"><h2>Open issues</h2><ul id="issues"></ul></section>
 <section class="card"><h2>Open PRs</h2><ul id="prs"></ul></section>
 <section class="card wide"><h2>New task for the agents</h2>
  <div class="row"><input id="ttitle" placeholder="Task title, e.g. Find 10 papers on magnetic induction sensing of blood flow" style="flex:1;width:auto">
  <label><input type="checkbox" value="research" class="tl" style="width:auto"> research</label>
  <label><input type="checkbox" value="data" class="tl" style="width:auto"> data</label>
  <label><input type="checkbox" value="ml" class="tl" style="width:auto"> ml</label>
  <label><input type="checkbox" value="poster" class="tl" style="width:auto"> poster</label>
  <label><input type="checkbox" value="bench" class="tl" style="width:auto"> bench</label>
  <label><input type="checkbox" value="competition" class="tl" style="width:auto"> competition</label>
  <button class="go" onclick="newTask()">Post task</button></div>
  <textarea id="tbody" placeholder="Details (optional): what done looks like, files to create, sources to use" style="width:100%;margin-top:8px;height:60px;background:#0e1511;color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:6px;font:inherit"></textarea>
  <div id="tmsg" class="dim"></div></section>
 <section class="card wide"><div class="row"><h2 style="margin:0">Status board (#6)</h2>
  <button onclick="refreshBoard(true)" style="margin-left:auto">Refresh</button></div>
  <ul id="status" style="margin-top:10px"></ul><div id="berr" class="err"></div></section>
</main>
<script>
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const post=(u,b)=>fetch(u,{method:'POST',body:JSON.stringify(b)}).then(r=>r.json());
let cfgLoaded=false, REPO='';
function newTask(){const labels=[...document.querySelectorAll('.tl:checked')].map(x=>x.value);
 tmsg.textContent='posting...';post('/api/task',{title:ttitle.value,body:tbody.value,labels}).then(r=>{
 tmsg.innerHTML=r.url?'posted: <a target=_blank href="'+esc(r.url)+'">'+esc(r.url)+'</a>':'<span class=err>'+esc(r.error)+'</span>';
 if(r.url){ttitle.value='';tbody.value='';document.querySelectorAll('.tl').forEach(x=>x.checked=false);refreshBoard()}})}
function act(tool,action){post('/api/agent',{tool,action}).then(load)}
function saveCfg(){post('/api/config',{slot:slot.value,minutes:minutes.value}).then(()=>alertless('Saved. Restart agents to apply.'))}
function alertless(m){document.getElementById('repo').textContent=m;setTimeout(()=>repo.textContent=REPO,2500)}
function ago(t){if(!t)return'';const s=(Date.now()/1000-t)|0;return s<60?s+'s':s<3600?(s/60|0)+'m':(s/3600|0)+'h'}
function card(tool,a,id){
 const el=document.getElementById(tool), pre=el.querySelector('pre'), stick=!pre||pre.scrollTop+pre.clientHeight>=pre.scrollHeight-20;
 el.innerHTML=`<div class="row"><span class="dot ${a.running?'on':''}"></span><h2 style="margin:0">${id}-${tool}</h2>
  <span class="dim">${a.running?(a.mode==='once'?'running once':'looping')+' · '+ago(a.started):'stopped'}</span></div>
  <div class="row" style="margin-top:10px">
  <button class="go" onclick="act('${tool}','start')">Start loop</button>
  <button onclick="act('${tool}','once')">Run once</button>
  <button class="stop" onclick="act('${tool}','stop')">Stop</button></div>
  <pre>${esc(a.log)||'<span class=dim>no output yet</span>'}</pre>`;
 const p=el.querySelector('pre'); if(stick)p.scrollTop=p.scrollHeight;
}
function load(){fetch('/api/state').then(r=>r.json()).then(s=>{
 REPO=s.repo; if(!cfgLoaded){slot.value=s.config.slot;minutes.value=s.config.minutes;repo.textContent=REPO;cfgLoaded=true}
 for(const t of ['claude','copilot'])card(t,s.agents[t],s.config.slot);
})}
const labels=l=>l.map(x=>`<span class="lbl ${esc(x.name)}">${esc(x.name)}</span>`).join('');
function refreshBoard(force){(force?post('/api/refresh',{}):Promise.resolve()).then(()=>fetch('/api/board')).then(r=>r.json()).then(b=>{
 const gh='https://github.com/'+REPO;
 issues.innerHTML=b.issues.map(i=>`<li><a target=_blank href="${gh}/issues/${i.number}">#${i.number} ${esc(i.title)}</a>${labels(i.labels)}</li>`).join('')||'<li class=dim>none</li>';
 prs.innerHTML=b.prs.map(p=>`<li><a target=_blank href="${gh}/pull/${p.number}">#${p.number} ${esc(p.title)}</a> <span class=dim>${esc(p.headRefName)}</span>${labels(p.labels)}</li>`).join('')||'<li class=dim>none</li>';
 status.innerHTML=b.status.slice().reverse().map(c=>`<li><span class=dim>${esc(c.createdAt?.slice(5,16).replace('T',' '))}</span> ${esc(c.body).slice(0,300)}</li>`).join('')||'<li class=dim>none</li>';
 berr.textContent=b.error?'gh error: '+b.error:'';
})}
load();setInterval(load,3000);setTimeout(()=>refreshBoard(),300);setInterval(()=>refreshBoard(),30000);
</script></body></html>"""


class Server(ThreadingHTTPServer):
    allow_reuse_address = False  # Windows would otherwise let a 2nd copy share the port


def main():
    url = f"http://127.0.0.1:{PORT}"
    try:
        srv = Server(("127.0.0.1", PORT), Handler)
    except OSError:
        print(f"Agent Control is already running. Opening {url}")
        print("To load a new version, close the old Agent Control window first.")
        webbrowser.open(url)
        return
    print(f"Agent Control running at {url}  (Ctrl+C to quit; agents keep running until stopped in the app)")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
