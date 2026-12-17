"""Windowed launcher. CLI operations signal success via their process exit code."""

import sys
import tempfile
from pathlib import Path

from app import Companion, main, tk
from builds import RESOURCES, extract, read_pack, write


def check():
    import psutil
    import pypdf
    import win32com.client
    import win32gui
    import win32process

    from shape_match import rank, reference, winner

    assert psutil.Process().pid and pypdf.__version__
    assert (
        win32com.client.Dispatch
        and win32gui.GetForegroundWindow
        and win32process.GetWindowThreadProcessId
    )
    with tempfile.TemporaryDirectory() as folder:
        home = Path(folder)
        pack = read_pack(RESOURCES / "examples/monk.json")
        read_pack(RESOURCES / "examples/witch.json")
        write(home / "Monk.json", pack)
        root = tk.Tk()
        root.withdraw()
        ui = Companion(root, home)
        ui.language()
        ui.select("Monk")
        ui.level.set("2")
        ui.move("g1_2")
        root.update()
        assert ui.i == 1 and ui.photo.width() > 0
        ui.close()
        files = ["g1_2 1.jpg", "g1_2 2.jpg"]
        assert winner(rank(reference(files[0]), files)) == files[0]


def run(args):
    if not args:
        main()
    elif args == ["--self-test"]:
        check()
    elif len(args) == 2 and args[0] == "--validate":
        read_pack(args[1])
    elif len(args) == 3 and args[0] == "--extract":
        text = extract(args[1])
        with Path(args[2]).open("x", encoding="utf8") as stream:
            stream.write(text)
    elif args == ["--licenses"]:
        import os

        os.startfile(str(RESOURCES / "licenses"))
        # One-file temporary resources vanish at exit, so keep this process alive.
        from tkinter import messagebox

        messagebox.showinfo(
            "Homeward", "Keep this dialog open while reading the licenses."
        )
    else:
        return 2
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    else:
        try:
            result = run(sys.argv[1:])
        except Exception:
            result = 1
        raise SystemExit(result)
