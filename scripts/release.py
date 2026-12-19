#!/usr/bin/env python3
"""Build a reproducible extension, skill and toolbar release with a combined digest list."""
import argparse
import hashlib
import json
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


def compare_payload(unsigned, signed):
    """Check packaging consistency. Firefox must still validate the signature."""
    if signed.is_symlink() or not signed.is_file():
        raise ValueError("Missing or unexpected signed artifact")
    required = {"META-INF/mozilla.rsa", "META-INF/mozilla.sf", "META-INF/manifest.mf"}
    optional = {"META-INF/cose.manifest", "META-INF/cose.sig"}
    with zipfile.ZipFile(unsigned) as source, zipfile.ZipFile(signed) as result:
        names = set(result.namelist())
        metadata = names - set(source.namelist())
        if len(names) != len(result.namelist()) or not required <= metadata or metadata - required - optional:
            raise ValueError("Unexpected XPI contents")
        if result.testzip() is not None:
            raise ValueError("Damaged XPI")
        for name in source.namelist():
            left, right = source.read(name), result.read(name)
            if name == "manifest.json":
                left, right = json.loads(left), json.loads(right)
            if left != right:
                raise ValueError(f"Different file in XPI: {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-signed", action="store_true", help="Compare and checksum the Mozilla-signed XPI in dist")
    args = parser.parse_args()
    addon = build.build()
    folder = addon.parent
    version = addon.stem.removeprefix("clover-firefox-portals-")
    skill = pack(folder / f"firefox-portals-skill-{version}.zip", build.ROOT / "skills",
                 ["firefox-portals/SKILL.md", "firefox-portals/agents/openai.yaml"])
    toolbar = pack(folder / f"clover-translate-toolbar-{version}.zip", build.ROOT,
                   ["toolbar/README.md", "toolbar/install.py", "toolbar/translate.css"])
    artifacts = [addon, skill, toolbar]
    if args.include_signed:
        signed = folder / f"clover-portals-{version}.xpi"
        compare_payload(addon, signed)
        artifacts.append(signed)
    (folder / "SHA256SUMS").write_text("".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in artifacts))
