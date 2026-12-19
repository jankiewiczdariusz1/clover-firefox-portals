#!/usr/bin/env python3
"""Build a reproducible Firefox ZIP containing only the reviewed extension files."""
import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = ("background.js", "catalog.js", "icon.svg", "manifest.json", "popup.css",
         "popup.html", "popup.js", "probe.js", "assistant.js", "excerpt.js", "prompts.js",
         "fields.js", "forms.js", "guide.js", "tools.js", "desk.html", "desk.js")


def build():
    source = ROOT / "extension"
    version = json.loads((source / "manifest.json").read_text())["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Invalid version")
    if set(p.name for p in source.iterdir()) != set(FILES):
        raise ValueError("Check extension file allowlist")
    out = ROOT / "dist" / f"clover-firefox-portals-{version}.zip"
    out.parent.mkdir(exist_ok=True)
    if out.is_symlink():
        raise ValueError("Unexpected output symlink")
    with zipfile.ZipFile(out, "w") as archive:
        for name in FILES:
            item = source / name
            if item.is_symlink() or not item.is_file():
                raise ValueError(name)
            entry = zipfile.ZipInfo(name, (2025, 1, 1, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, item.read_bytes())
    checksum = hashlib.sha256(out.read_bytes()).hexdigest()
    (out.parent / "SHA256SUMS").write_text(f"{checksum}  {out.name}\n")
    print(checksum, out.name)
    return out


if __name__ == "__main__":
    build()
