#!/usr/bin/env python3
"""Install or remove a scoped Firefox userChrome.css block in an explicit profile."""
import argparse
import datetime
import hashlib
import os
from pathlib import Path
import tempfile

START = b"/* BEGIN Clover Firefox Portals Translate */"
END = b"/* END Clover Firefox Portals Translate */"
PREF = b"toolkit.legacyUserProfileCustomizations.stylesheets"
# Only replace a known standalone predecessor. Never discard unknown rules.
PREVIOUS = "be8269ed560208b3d4c1fb86795fa6e29ae9e7bb5877e96f6a3061dc71586fc9"


def update(data, body, remove):
    if data.count(START) != data.count(END) or data.count(START) > 1:
        raise ValueError("Check existing Clover markers")
    if START in data:
        a, b = data.index(START), data.index(END)
        if b < a:
            raise ValueError("Unexpected marker order")
        start = a - 1 if a and data[a-1:a] == b"\n" else a
        stop = b + len(END)
        if data[stop:stop+1] == b"\n":
            stop += 1
        data = data[:start] + data[stop:]
    if remove:
        return data
    return data + b"\n" + START + b"\n" + body.strip() + b"\n" + END + b"\n"


def install(profile, remove=False, check=False, label="auto"):
    profile = Path(profile).expanduser().resolve(strict=True)
    if not (profile/"prefs.js").is_file() or profile.stat().st_uid != os.getuid():
        raise ValueError("Choose your own Firefox profile directory with prefs.js")
    css = profile/"chrome"/"userChrome.css"
    user = profile/"user.js"
    if css.parent.is_symlink() or any(p.is_symlink() for p in (css, user)):
        raise ValueError("Review symlinks manually")
    bodies = {css: Path(__file__).with_name("translate.css").read_bytes(),
              user: b'user_pref("' + PREF + b'", true);'}
    if label == "pl":
        bodies[css] = bodies[css].replace(b"#translations-button:lang(pl)", b"#translations-button")
    planned = []
    for path, body in bodies.items():
        old = path.read_bytes() if path.exists() else b""
        if path == user and PREF in old and START not in old:
            if not remove and b'false' in b'\n'.join(line for line in old.splitlines() if PREF in line):
                raise ValueError("Profile explicitly disables custom styles. No changes.")
            continue
        if not remove and path == css and hashlib.sha256(old).hexdigest() == PREVIOUS:
            base = b""
        else:
            base = old
        new = update(base, body, remove)
        if old != new:
            planned.append((path, old, new))
    if not planned:
        print("No changes needed")
        return
    if check:
        for path, _, _ in planned:
            print("Would update", path)
        return
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup = profile/"clover-translation-backups"/stamp
    if backup.parent.is_symlink():
        raise ValueError("Review backup path")
    backup.mkdir(mode=0o700, parents=True)
    print("Private backup", backup)
    for path, before, _ in planned:
        dest = backup / (path.name if path.exists() else path.name + ".absent")
        with dest.open("xb") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write(before)
        if dest.read_bytes() != before:
            raise IOError("Backup check failed")
    for path, before, after in planned:
        if (path.read_bytes() if path.exists() else b"") != before:
            raise IOError("File changed, please re-check")
        path.parent.mkdir(mode=0o700, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
            f.write(after)
        os.replace(f.name, path)
        if path.read_bytes() != after:
            raise IOError("Write check failed")
        print("Updated", path)
    print("Restart Firefox when convenient. Check the custom styles preference after removal.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, help="Local Firefox profile directory")
    parser.add_argument("--remove", action="store_true", help="Remove only Clover-managed blocks")
    parser.add_argument("--check", action="store_true", help="Show planned changes without writing")
    parser.add_argument("--label", choices=("auto", "pl"), default="auto", help="Force Polish button labels or follow the browser UI")
    options = parser.parse_args()
    install(options.profile, options.remove, options.check, options.label)
