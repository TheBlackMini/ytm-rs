#!/usr/bin/env python3
"""Build the plug-in and write the installable archive.

The plug-in is a native binary now, so the archive is built from the compiled
release binary plus the `.sdPlugin` folder. Python's zipfile keeps the archive
portable without needing Node, a zip command, or extra crates.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

PLUGIN = "com.grapedjuice.ytmrs.sdPlugin"
ARCHIVE = "com.grapedjuice.ytmrs.streamDeckPlugin"


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    source = root / PLUGIN
    if not (source / "manifest.json").is_file():
        print(f"missing {source / 'manifest.json'}", file=sys.stderr)
        return 1

    cargo = shutil.which("cargo")
    if cargo is None:
        print("cargo is not on PATH", file=sys.stderr)
        return 1

    subprocess.run([cargo, "build", "--release", "--locked"], cwd=root, check=True)

    binary_name = "ytm-rs-streamdeck" + (".exe" if os.name == "nt" else "")
    binary = root / "target" / "release" / binary_name
    if not binary.is_file():
        print(f"missing {binary}", file=sys.stderr)
        return 1

    dist = root / "dist"
    dist.mkdir(exist_ok=True)
    target = dist / ARCHIVE

    with tempfile.TemporaryDirectory(dir=dist) as temporary:
        stage = Path(temporary) / PLUGIN
        shutil.copytree(source, stage, ignore=shutil.ignore_patterns("bin"))
        bindir = stage / "bin"
        bindir.mkdir()
        shutil.copy2(binary, bindir / binary_name)

        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(stage.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(stage.parent))

    size = target.stat().st_size
    print(f"wrote {target.relative_to(root)} ({size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
