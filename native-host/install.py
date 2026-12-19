#!/usr/bin/python3 -IB
"""Install or remove the per-user Native Messaging host. Does not edit Firefox profiles."""
import datetime
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import portals
import local

home = Path.home()
executable = home / ".local/bin/clover-portals"
manifest = home / ".mozilla/native-messaging-hosts" / (portals.HOST + ".json")
payload = {"name": portals.HOST, "description": "Clover Firefox Portals local bridge",
           "path": str(executable), "type": "stdio", "allowed_extensions": [portals.EXTENSION]}
files = {executable: (Path(portals.__file__).read_bytes(), 0o700),
         manifest: ((json.dumps(payload, indent=2) + "\n").encode(), 0o600)}


helper = home / ".local/bin/clover-portals-local"
descriptor = {**payload, "name": local.HOST, "path": str(helper), "description": "Clover Portals local tools"}
files[helper] = (Path(local.__file__).read_bytes(), 0o700)
files[manifest.with_name(local.HOST + ".json")] = ((json.dumps(descriptor, indent=2) + "\n").encode(), 0o600)


def main():
    if sys.argv[1:] not in ([], ["--remove"], ["--check"]):
        raise SystemExit("Use install.py [--check | --remove]")
    if sys.platform != "linux" or os.getuid() == 0:
        raise SystemExit("Run as a regular Linux desktop user.")
    os.umask(0o077)
    for path in files:
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise SystemExit(f"Unexpected destination {path}")
    if "--remove" in sys.argv:
        for path, (data, _) in files.items():
            if path.exists() and path.read_bytes() != data:
                raise SystemExit(f"Refusing to delete modified file {path}")
        for path in reversed(files):
            path.unlink(missing_ok=True)
        return
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    for path, (data, mode) in files.items():
        if "--check" not in sys.argv:
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists() and path.read_bytes() != data:
                shutil.copyfile(path, path.with_name(path.name + ".bak-" + stamp))
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
                f.write(data)
                os.fchmod(f.fileno(), mode)
            os.replace(f.name, path)
        if not path.is_file() or path.read_bytes() != data or path.stat().st_mode & 0o777 != mode:
            raise SystemExit(f"Check failed for {path}")
        print("OK", path)


if __name__ == "__main__":
    main()
