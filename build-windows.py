"""Build on Windows x64 from a clean checkout and virtual environment."""

import hashlib
import importlib.metadata as metadata
import os
import shutil
import sys
from pathlib import Path

import PyInstaller.__main__

root = Path(__file__).resolve().parent
os.chdir(root)
if sys.platform != "win32" or sys.maxsize <= 2**32:
    raise SystemExit("Use 64-bit Windows Python")
name = "Homeward-POE2"
assets = []
for pattern in (
    "maps/*.jpg",
    "maps/index.json",
    "examples/monk.json",
    "examples/witch.json",
    "notices/maps-LICENSE.txt",
    "notices/poe2overlay-LICENSE.txt",
):
    for file in sorted(root.glob(pattern)):
        assets.extend(
            [
                "--add-data",
                f"{file};{file.parent.name if file.parent.name != 'notices' else 'licenses'}",
            ]
        )
licenses = root / "build" / "licenses"
licenses.mkdir(parents=True, exist_ok=True)
for module in (
    "Pillow",
    "numpy",
    "opencv-python-headless",
    "psutil",
    "pypdf",
    "pywin32",
    "pyinstaller",
    "setuptools",
):
    dist = metadata.distribution(module)
    for file in dist.files or []:
        if (
            file.name.lower().startswith(("license", "copying", "notice"))
            and ".." not in file.parts
        ):
            src = Path(dist.locate_file(file))
            if src.is_file():
                assets.extend(
                    ["--add-data", f"{src};licenses/{module}/{file.parent.as_posix()}"]
                )
for src in (
    Path(sys.base_prefix) / "LICENSE.txt",
    *Path(sys.base_prefix, "tcl").glob("*/license.terms"),
):
    if src.is_file():
        dest = licenses / (
            "Python.txt" if src.suffix == ".txt" else src.parent.name + ".txt"
        )
        shutil.copyfile(src, dest)
        assets.extend(["--add-data", f"{dest};licenses"])
PyInstaller.__main__.run(
    [
        "--onefile",
        "--windowed",
        "--clean",
        "--noconfirm",
        "--noupx",
        "--name",
        name,
        "--specpath",
        str(root / "build"),
        "--paths",
        str(root / "src"),
        *assets,
        str(root / "src" / "portable.py"),
    ]
)
exe = root / "dist" / (name + ".exe")
digest = hashlib.sha256(exe.read_bytes()).hexdigest()
(exe.parent / "SHA256SUMS.txt").write_text(f"{digest}  {exe.name}\n", encoding="ascii")
print(exe.name, exe.stat().st_size, digest)
