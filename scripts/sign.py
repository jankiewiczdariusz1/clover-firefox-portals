#!/usr/bin/env python3
"""Check an unsigned build or submit it to Mozilla for unlisted signing."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--submit", action="store_true", help="Send reviewed extension sources to Mozilla")
    parser.add_argument("--web-ext", default="web-ext")
    args = parser.parse_args()
    binary = shutil.which(args.web_ext)
    keys = all(os.environ.get(k) for k in ("WEB_EXT_API_KEY", "WEB_EXT_API_SECRET"))
    if not binary:
        raise SystemExit("Install Mozilla web-ext first.")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in build.FILES:
            source = build.ROOT / "extension" / name
            if source.is_symlink() or not source.is_file():
                raise SystemExit("Check extension sources.")
            shutil.copyfile(source, folder / name)
        version = json.loads((folder/"manifest.json").read_text())["version"]
        archive = build.ROOT / "dist" / f"clover-firefox-portals-{version}.zip"
        if not archive.is_file() or archive.is_symlink():
            raise SystemExit("Run scripts/release.py first.")
        with zipfile.ZipFile(archive) as z:
            if z.namelist() != list(build.FILES) or any(z.read(n) != (folder/n).read_bytes() for n in build.FILES):
                raise SystemExit("Rebuild and review the package.")
        subprocess.run([binary, "lint", "--source-dir", tmp, "--no-input"], check=True)
        print("AMO credentials configured" if keys else "AMO credentials missing")
        if args.submit:
            if not keys:
                raise SystemExit("Set WEB_EXT_API_KEY and WEB_EXT_API_SECRET privately.")
            subprocess.run([binary, "sign", "--channel", "unlisted", "--source-dir", tmp,
                            "--artifacts-dir", str(build.ROOT / "web-ext-artifacts"), "--no-input"], check=True)


if __name__ == "__main__":
    main()
