"""Run with python3 -IB tests/firefox.py /path/to/web-ext /path/to/firefox.

The isolated test copy grants access to one loopback fixture instead of
simulating a user toolbar click. Release files and browser profile are untouched.
"""
import http.server
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[1]


class Site(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path.startswith('/stage/'):
            print(self.path,flush=True)
            if "failed" in self.path:
                self.server.failed = True
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(b'<html lang="en"><nav><a href="/settings">Settings</a></nav>'
                         b'<p id="sample">This is an example of a short passage taken from a page.</p>'
                         b'<form><p id="private">Never include this</p></form>'
                         b'<form><label>First name<input name="first"></label><input autocomplete="family-name">'
                         b'<input type=email id="email"><input name="city"><input name="phone" readonly>'
                         b'<input type=tel name="otp"><input type=email hidden><input name="company" value="Keep">'
                         b'<input name="email" type=checkbox><input type=email style="opacity:0"></form><form><input type=email><input autocomplete="cc-name"></form>'
                         b'<form><input type=email><input type=password></form>'
                         b'<form action="https://example.org/"><input type=email></form>'
                         b'<article><p>Orchard report</p><form><p>Private</p></form></article>'
                         b'<p role="alert">403 Access denied</p>'
                         + b'<p>This paragraph is written in English and covers the way to translate a website.</p>'*20
                         + b'</html>')


def run(home, server):
    env = dict(os.environ, HOME=str(home), XDG_RUNTIME_DIR=str(home),
               MOZ_HEADLESS="1", NO_UPDATE_NOTIFIER="1")
    env.pop("XDG_CONFIG_HOME", None)
    env.pop("XDG_DATA_HOME", None)
    subprocess.run([sys.executable, "-IB", "native-host/install.py"], cwd=ROOT, env=env, check=True)
    cli = home / ".local/bin/clover-portals"

    def call(*args):
        response = subprocess.run([cli, *args], env=env, timeout=12, capture_output=True)
        return json.loads(response.stdout) if response.stdout else {}

    ext = home / "extension"
    shutil.copytree(ROOT / "extension", ext)
    origin = f"http://127.0.0.1:{server.server_port}"
    file = ext / "manifest.json"
    manifest = json.loads(file.read_text())
    manifest["permissions"].append("http://127.0.0.1/*")
    file.write_text(json.dumps(manifest))
    file = ext / "catalog.js"
    file.write_text(file.read_text().replace("https://github.com", origin)
                    .replace('u.protocol !== "https:"', 'u.protocol !== "http:"'))
    file = ext / "fields.js"
    file.write_text(file.read_text().replace('action.protocol!=="https:"','action.protocol!=="http:"'))
    file = ext / "probe.js"
    file.write_text(file.read_text().replace('u.protocol !== "https:"', 'u.protocol !== "http:"'))
    shutil.copyfile(ROOT/"toolbar"/"translate.css",ext/"translate.css")
    file = ext / "assistant.js"
    file.write_text(file.read_text().replace('startsWith("https://")', 'startsWith("http://127.0.0.1:")'))
    # Record only synthetic cloud calls in the isolated test. No network or credentials.
    file = ext / "desk.js"
    file.write_text(file.read_text().replace(
        "const native=msg=>browser.runtime.sendNativeMessage",
        'window.testCloud=[]; const native=msg=>msg.op==="luna" ? '
        '(window.testCloud.push(msg),Promise.resolve({text:"Test result"})) : browser.runtime.sendNativeMessage'))
    file = ext / "background.js"
    file.write_text(file.read_text().replace("setBridge(bridge)", "setBridge(true)") + """
browser.tabs.onUpdated.addListener(async (id, info) => {
  if (info.status !== 'complete') return;
  const tab = await browser.tabs.get(id);
  if (!tab.url?.startsWith('http://127.0.0.1:')) return;
  const frame = document.createElement('iframe');
  frame.src = browser.runtime.getURL("popup.html");
  document.body.append(frame);
  await new Promise(resolve=>frame.onload=resolve);
  const win = frame.contentWindow;
  const el = key => win.document.getElementById(key);
  const select = key => browser.tabs.executeScript(id, {code:
    'window.getSelection().selectAllChildren(document.getElementById("' + key + '")); true;'});
  win.document.querySelector('[data-view="language"]').click();
  if (el("language").hidden || el("target").options.length !== 16) return;
  await el("detect").onclick();
  if (!el("detected").textContent.includes("(en)")) return;
  await select("private");
  await el("pick").onclick();
  if (el("source").value) return;
  await select("sample");
  await el("pick").onclick();
  if (!el("source").value.startsWith("This is an example")) return;
  el("target").value="pl";
  el("make").click();
  if (!el("draft").value.includes("This is an example") || el("review").hidden) return;
  el("clear").click();
  if (el("source").value || el("draft").value) return;
  win.document.querySelector('[data-view="forms"]').click();
  const read=async code=>(await browser.tabs.executeScript(id,{code}))[0];
  const preview=async()=>{
    await el("preview").onclick();
    return Array.from(el("rows").children);
  };
  const log = stage=>fetch(tab.url+"stage/"+encodeURIComponent(stage));
  const rows=await preview();
  await log(rows.length+"-"+el("formStatus").textContent);

  if (rows.length!==4) return;
  el("card").value="Imię: Ada\\nNazwisko: Example\\nEmail: test@example.org\\nMiasto: Paris";
  el("propose").click();
  if (rows.map(r=>r.lastChild.value).join("|")!=="Ada|Example|test@example.org|Paris") return;
  for (const [i,row] of rows.entries()){
    if (row.querySelector("input").checked) return;
    row.querySelector("input").checked=i!==1;

  }
  if (await read('document.querySelector("input").value')) return;
  await read('document.querySelector("[name=city]").name="password"');
  await el("apply").onclick();
  await log(el("formStatus").textContent);
  if (await read('Array.from(document.querySelectorAll("input")).slice(0,4).map(n=>n.value).join("|")')!=="Ada||test@example.org|") return;
  await read('document.getElementById("email").value="edit@example.org"');
  await el("undo").onclick();
  await log(el("formStatus").textContent);
  if (await read('document.querySelector("input").value') || await read('document.getElementById("email").value')!=="edit@example.org") return;
  const errors=await win.pageRequest("errors");
  if (errors.errors.join()!=="denied") return;
  const article=await win.pageRequest("article");
  if (article.text!=="Orchard report") return;
  const targets=await win.pageRequest("targets");
  if (targets.choices.join()!=="settings") return;
  if (!(await win.pageRequest("guide",{choice:"settings"},targets)).ok) return;
  if ((await win.pageRequest("guide",{choice:"delete"},targets)).ok) return;
  const guard=await browser.runtime.sendNativeMessage("pl.clover.portals_local",{op:"unknown"});
  if (guard.error!=="unavailable") return;
  const key=crypto.randomUUID();
  globalThis.cloverDrafts.set(key,{text:article.text,task:"summary",lang:"pl"});
  const desk=document.createElement("iframe");
  desk.src=browser.runtime.getURL("desk.html")+"#"+key;
  document.body.append(desk);
  await new Promise(resolve=>desk.onload=resolve);
  await new Promise(resolve=>setTimeout(resolve,300));
  const field=k=>desk.contentDocument.getElementById(k);
  if (globalThis.cloverDrafts.has(key) || field("source").value!==article.text) return;
  if (!field("luna").textContent.includes("OpenAI") || !el("cloudGuide").textContent.includes("OpenAI")) return;
  field("luna").click();
  if (desk.contentWindow.testCloud.length!==0) return;
  await desk.contentWindow.analyze(true);
  const calls=desk.contentWindow.testCloud;
  if (calls.length!==1 || calls[0].text!==article.text || calls[0].op!=="luna" || calls[0].task!=="summary") return;
  if (field("out").value!=="Test result") return;
  await log("cloud-isolation-ok");
  field("clear").click();
  if (field("source").value) return;
  await log("desk-and-guide-ok");
  const style = document.createElement('link');
  style.rel = 'stylesheet';
  style.href = browser.runtime.getURL("translate.css");
  document.head.append(style);
  await new Promise(resolve=>style.onload=resolve);
  const bar = document.createElement('div');
  bar.id = "urlbar";
  bar.lang = "pl";
  const control = document.createElement('span');
  control.id = "translations-button";
  bar.append(control);
  document.body.append(bar);
  const colour=()=>getComputedStyle(control).backgroundColor;
  if (colour() !== 'rgb(0, 86, 179)') return;
  if (!getComputedStyle(control).getPropertyValue('--clover-translate').includes('Tłumacz')) return;
  control.setAttribute("translationsactive","true");
  if (colour() !== 'rgb(0, 100, 73)') return;
  bar.setAttribute('usertyping','true');
  if (getComputedStyle(control).display !== 'none') return;
  await read('document.querySelectorAll("form").forEach(n=>n.remove()); true');
  await inspect();
});
""")
    with_model = os.environ.get("CLOVER_TEST_LOCAL") == "1"
    if with_model:
        import base64
        import io
        from reportlab.pdfgen.canvas import Canvas
        sample = io.BytesIO()
        pdf = Canvas(sample)
        pdf.drawString(30, 750, "The orchard has 14 apple trees. Picking begins on Monday.")
        pdf.save()
        check = """
  field("clear").click();
  const data = atob("SAMPLE_DATA");
  const input = new desk.contentWindow.DataTransfer();
  input.items.add(new desk.contentWindow.File([Uint8Array.from(data, c=>c.charCodeAt(0))],
    'test.pdf',{type:'application/pdf'}));
  field('file').files=input.files;
  await log("files-"+field("file").files.length);
  await field('file').onchange();
  if (!field('source').value.includes("14 apple")) {const direct=await browser.runtime.sendNativeMessage("pl.clover.portals_local",{op:"pdf",data:btoa(data)});
    await log("pdf-failed-"+field("notice").textContent+"-"+(direct.error||"direct-ok"));return;}
  await log("pdf-ok");
  await field('run').onclick();
  if (!field('out').value.includes("14")) {await log("ai-failed");return;}
  await log("local-ai-ok");
""".replace("SAMPLE_DATA",base64.b64encode(sample.getvalue()).decode())
        file.write_text(file.read_text().replace('  await log("cloud-isolation-ok");', check+'  await log("cloud-isolation-ok");'))
    with tempfile.TemporaryFile() as logs:
        proc = subprocess.Popen([sys.argv[1], "run", "-s", str(ext), "-f", sys.argv[2],
                                 "--no-reload", "--no-input", "--start-url", "about:blank",
                                 "--args=-headless"], env=env, start_new_session=True,
                                stdout=logs, stderr=logs)
        try:
            for _ in range(60):
                if call("status").get("state") == "idle":
                    break
                time.sleep(.4)
            else:
                raise RuntimeError("Firefox host not connected")
            assert call("open", "router") == {"ok": False}
            assert call("open", "github") == {"ok": True, "opened": "github"}
            for _ in range(380 if with_model else 30):
                time.sleep(.3)
                if getattr(server,"failed",False):
                    raise RuntimeError("Browser fixture failed")
                result = call("status")
                if result.get("highlighted"):
                    break
            assert result == {"ok": True, "state": "navigation",
                              "portal": "github", "highlighted": True}, result
            print("Firefox fixture and popup OK", result)
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGINT)
                try:
                    proc.wait(8)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGTERM)
                    proc.wait(5)
            logs.seek(0)
            print(logs.read().decode(errors="replace")[-700:])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as root, http.server.HTTPServer(("127.0.0.1", 0), Site) as site:
        threading.Thread(target=site.serve_forever, daemon=True).start()
        try:
            run(Path(root), site)
        finally:
            site.shutdown()
