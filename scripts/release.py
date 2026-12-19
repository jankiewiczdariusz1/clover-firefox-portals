#!/usr/bin/env python3
"""Build a reproducible extension, skill and toolbar release with a combined digest list."""
import hashlib
from pathlib import Path
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build


def pack(out, root, names):
    if out.is_symlink():
        raise ValueError("Unexpected output symlink")
    with zipfile.ZipFile(out, "w") as archive:
        for name in names:
            source = root / name
            if source.is_symlink() or not source.is_file():
                raise ValueError(name)
            item = zipfile.ZipInfo(name, (2025, 1, 1, 0, 0, 0))
            item.external_attr = 0o100644 << 16
            archive.writestr(item, source.read_bytes())
    with zipfile.ZipFile(out) as archive:
        if archive.testzip() or archive.namelist() != names:
            raise ValueError("Archive verification failed")
        for name in names:
            if archive.read(name) != (root / name).read_bytes():
                raise ValueError(name)
    return out


if __name__ == "__main__":
    addon = build.build()
    folder = addon.parent
    version = addon.stem.removeprefix("clover-firefox-portals-")
    skill = pack(folder / f"firefox-portals-skill-{version}.zip", build.ROOT / "skills",
                 ["firefox-portals/SKILL.md", "firefox-portals/agents/openai.yaml"])
    toolbar = pack(folder / f"clover-translate-toolbar-{version}.zip", build.ROOT,
                   ["toolbar/README.md", "toolbar/install.py", "toolbar/translate.css"])
    (folder / "SHA256SUMS").write_text("".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in (addon, skill, toolbar)))
