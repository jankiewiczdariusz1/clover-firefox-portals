import json
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
import tempfile
import time
import zipfile

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root/"native-host"), str(root/"scripts")]
import build
import load_atspi
import portals

assert load_atspi.is_load("Tymczasowo wczytaj dodatek…")
assert load_atspi.is_load("Load Temporary Add-on...")
assert load_atspi.is_picker("Wybierz plik manifest.json lub archiwum .xpi/.zip - Debugowanie")
assert not load_atspi.is_picker("Wybierz plik")
assert not load_atspi.is_load("Remove")
archive = build.build()
raw = archive.read_bytes()
assert build.build().read_bytes() == raw
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None and set(z.namelist()) == set(build.FILES)
    assert json.loads(z.read("manifest.json"))["browser_specific_settings"]["gecko"]["id"] == portals.EXTENSION
    for item in z.namelist():
        assert z.read(item) == (root/"extension"/item).read_bytes()
assert portals.clean({"ok": True, "portal": "router", "state": "page", "body": "private"}) == \
    {"ok": True, "portal": "router", "state": "page", "highlighted": False}
assert portals.clean({"ok": True, "portal": "github", "state": "private"}) == {"ok": False}
for invalid in [[], ["delete"], ["open", "https://example.org"], ["open", "router", "extra"]]:
    assert portals.command(invalid) is None
with tempfile.TemporaryDirectory() as d:
    env = dict(os.environ, HOME=d, XDG_RUNTIME_DIR=d)
    home = Path(d)
    installer = [sys.executable, "-IB", str(root/"native-host"/"install.py")]
    sp.run(installer, env=env, check=True)
    sp.run(installer+["--check"], env=env, check=True)
    client = home/".local/bin/clover-portals"
    native = home/".mozilla/native-messaging-hosts"/(portals.HOST+".json")
    assert json.loads(native.read_text())["allowed_extensions"] == [portals.EXTENSION]
    assert sp.run([client, native, "invalid"], env=env, capture_output=True).returncode == 2
    path = home/"clover-firefox-portals.sock"
    with sp.Popen([client, native, portals.EXTENSION], stdin=sp.PIPE, stdout=sp.PIPE, env=env) as host:
        try:
            for _ in range(100):
                if path.exists():
                    break
                time.sleep(.02)
            size, = struct.unpack("=I", host.stdout.read(4))
            assert json.loads(host.stdout.read(size)) == {"ready": True}
            assert path.stat().st_mode & 0o777 == 0o600
            with sp.Popen([client, "status"], stdout=sp.PIPE, env=env) as cli:
                size, = struct.unpack("=I", host.stdout.read(4))
                req = json.loads(host.stdout.read(size))
                assert req == {"action":"status","id":1}
                data = json.dumps({"id":1,"result":{"ok":True,"state":"idle","other":"private"}}).encode()
                host.stdin.write(struct.pack("=I",len(data))+data)
                host.stdin.flush()
                assert json.loads(cli.communicate(timeout=6)[0]) == {"ok":True,"state":"idle"}
        finally:
            host.stdin.close()
            host.wait(5)
    assert not path.exists()
    sp.run(installer+["--remove"],env=env,check=True)
    assert not native.exists() and not client.exists()
print("OK · package, AT-SPI guards, temporary install, native protocol and removal")

sys.path.insert(0,str(root/"toolbar"))
import install as toolbar
with tempfile.TemporaryDirectory() as tmp:
    profile = Path(tmp)
    (profile/"prefs.js").write_text("")
    css = profile/"chrome"/"userChrome.css"
    css.parent.mkdir()
    original = b'/* my unrelated rule */\n#app { color: red; }'
    css.write_bytes(original)
    user = profile/"user.js"
    user.write_bytes(b'// unrelated preference\n')
    toolbar.install(profile, check=True)
    assert css.read_bytes() == original
    toolbar.install(profile)
    changed = css.read_bytes()
    assert changed.startswith(original) and toolbar.PREF in user.read_bytes()
    toolbar.install(profile)
    assert changed == css.read_bytes()
    toolbar.install(profile, remove=True)
    assert css.read_bytes() == original and user.read_bytes() == b'// unrelated preference\n'
    user.write_bytes(b'user_pref("' + toolbar.PREF + b'", false);')
    try:
        toolbar.install(profile)
    except ValueError:
        pass
    else:
        raise AssertionError("Overrode explicit preference")
    assert css.read_bytes() == original
    print("OK · toolbar backup, idempotency, removal, preservation of unrelated rules")
    user.write_bytes(b'user_pref("' + toolbar.PREF + b'", true);')
    toolbar.install(profile, label="pl")
    assert b":lang(pl)" not in css.read_bytes() and "Tłumacz" in css.read_text()
    assert toolbar.START not in user.read_bytes()

sp.run([sys.executable, "-IB", str(root/"tests"/"local.py")], check=True)
