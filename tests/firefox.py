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
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(b'<nav><a href="/settings">Settings</a></nav>')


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
    file = ext / "probe.js"
    file.write_text(file.read_text().replace('u.protocol !== "https:"', 'u.protocol !== "http:"'))
    file = ext / "background.js"
    file.write_text(file.read_text().replace("setBridge(bridge)", "setBridge(true)") + """
browser.tabs.onUpdated.addListener(async (id, info) => {
  if (info.status !== 'complete') return;
  const tab = await browser.tabs.get(id);
  if (tab.url && tab.url.startsWith('http://127.0.0.1:')) await inspect();
});
""")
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
            for _ in range(30):
                time.sleep(.3)
                result = call("status")
                if result.get("highlighted"):
                    break
            assert result == {"ok": True, "state": "navigation",
                              "portal": "github", "highlighted": True}, result
            print("Firefox fixture OK", result)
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
