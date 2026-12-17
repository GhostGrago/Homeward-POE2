"""Homeward | POE2 Companion"""

import json
import re
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

from PIL import Image, ImageTk

from builds import CLASSES, HOME, RESOURCES, match_step, migrate, read_pack, write
from wegame import fetch_hero

MAPS = RESOURCES / "maps"
INDEX = json.loads((MAPS / "index.json").read_text("utf-8-sig"))
BG = "#101720"
GOLD = "#f7cc86"
FG = "#dae6eb"


AREA = re.compile(r'Generating level \d+ area "([^"]+)"')
# The CN 1.0 client logs the localized area name right after generating it.
SCENE = re.compile(r"\[SCENE\] Set Source \[([^\]]+)\]")
LEVEL = re.compile(
    r"\] : (.+?)\s*[（(][^）)]+[）)]\s*(?:目前等级[:：]|is now level)\s*(\d+)"
)
GAME_EXE = ("pathofexile_x64.exe", "pathofexile.exe", "pathofexile_x64steam.exe")
LOG_GUESSES = (
    r"C:\WeGameApps\rail_apps\流放之路：降临(2002052)\logs\Client.txt",
    r"C:\Program Files (x86)\Grinding Gear Games\Path of Exile 2\logs\Client.txt",
    r"C:\Program Files (x86)\Steam\steamapps\common\Path of Exile 2\logs\Client.txt",
)


def read_log(path):
    """Latest area id (lower-case), its localized name and level-up lines."""
    with Path(path).open("rb") as f:
        f.seek(max(0, f.seek(0, 2) - 131072))
        lines = f.read().decode("utf8", "replace").splitlines()
    zone, names, levels = "", {}, []
    for line in lines:
        if m := AREA.search(line):
            zone = m[1].lower()
        elif zone and (m := SCENE.search(line)) and m[1] != "(null)":
            names[zone] = m[1]
        elif m := LEVEL.search(line):
            levels.append((m[1], int(m[2])))
    return zone, names, levels


def area(path):
    return read_log(path)[0]


def find_log():
    """Client.txt of a running game, else a default install location."""
    try:
        import psutil

        for p in psutil.process_iter(["name", "exe"]):
            if (p.info["name"] or "").lower() in GAME_EXE and p.info["exe"]:
                log = Path(p.info["exe"]).parent / "logs" / "Client.txt"
                if log.is_file():
                    return str(log)
    except Exception:  # noqa: BLE001 - detection is best effort
        pass
    return next((g for g in LOG_GUESSES if Path(g).is_file()), "")


class Companion:
    def __init__(self, root, home=HOME):
        self.root = root
        self.home = home
        self.pool = ThreadPoolExecutor(2)
        self.log = None
        self.zone = self.seen = ""
        self.hero = None
        self.pending = False
        self.layout = 0
        self.mapwindow = None
        self.voice = tk.BooleanVar()
        try:
            self.cfg = json.loads((home / "prefs.json").read_text("utf8"))
        except (ValueError, OSError):
            self.cfg = {}
        self.cn = self.cfg.get("cn", False)
        self.job = self.cfg.get("class", "Custom")
        if self.job not in CLASSES:
            self.job = "Custom"
        self.level = tk.StringVar(value=str(self.cfg.get("level", 1)))
        log = self.cfg.get("log")
        self.log = log if log and Path(log).is_file() else None
        self.names = dict(self.cfg.get("areas") or {})  # learned from Client.txt
        self.who = self.cfg.get("who", "")
        self.seen_level = None
        self.pack = None
        self.load()
        root.title("Homeward  /  POE2 Companion")
        root.attributes("-topmost", True)
        root.configure(bg=BG)
        scale = max(1, root.winfo_fpixels("1i") / 96)
        root.geometry(f"{int(416 * scale)}x{int(500 * scale)}")
        root.minsize(int(410 * scale), int(390 * scale))
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.ui()
        root.after(1500, self.tick)

    def t(self, en, zh):
        return zh if self.cn else en

    def load(self):
        try:
            self.pack = read_pack(self.home / (self.job + ".json"))
        except (OSError, ValueError):
            self.pack = None

    def save(self):
        write(
            self.home / "prefs.json",
            dict(
                cn=self.cn,
                **{"class": self.job},
                level=self.lv(),
                log=self.log,
                areas=self.names,
                who=self.who,
            ),
        )

    def zname(self, k):
        v = INDEX[k]
        if self.cn:
            return self.names.get(k) or v.get("cn") or v.get("tw") or v["name"]
        return v["name"].title()

    def close(self):
        self.save()
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()

    def lv(self):
        try:
            return min(100, max(1, int(self.level.get())))
        except ValueError:
            return 1

    def row(self):
        bar = tk.Frame(self.root, bg=BG)
        bar.pack(fill="x", padx=10, pady=4)
        return bar

    def button(self, bar, text, fn):
        tk.Button(
            bar,
            text=text,
            command=fn,
            bg="#243443",
            fg=FG,
            activebackground=GOLD,
            relief="flat",
            padx=6,
            pady=3,
        ).pack(side="left", padx=2, expand=True, fill="x")

    def label(self, bar, text):
        tk.Label(bar, text=text, bg=BG, fg=GOLD).pack(side="left", padx=4)

    def language(self):
        self.cn = not self.cn
        self.save()
        if self.mapwindow:
            self.mapwindow.destroy()
            self.mapwindow = None
        self.ui()

    def ui(self):
        for child in self.root.winfo_children():
            if not isinstance(child, tk.Toplevel):
                child.destroy()
        t = self.t
        b = self.button
        bar = self.row()
        self.label(bar, "HOMEWARD" + t("", "  ·  归途"))
        b(bar, t("简体中文", "English"), self.language)
        b(bar, t("Import JSON", "导入攻略"), self.import_pack)
        bar = self.row()
        classes = [t(k, v) for k, v in CLASSES.items()]
        box = ttk.Combobox(bar, values=classes, state="readonly", width=14)
        box.pack(side="left")
        box.current(list(CLASSES).index(self.job))
        box.bind(
            "<<ComboboxSelected>>", lambda _: self.select(list(CLASSES)[box.current()])
        )
        self.label(bar, t("Level", "等级"))
        spin = ttk.Spinbox(
            bar, from_=1, to=100, width=5, textvariable=self.level, command=self.sync
        )
        spin.pack(side="left")
        spin.bind("<Return>", lambda _: self.sync())
        b(bar, t("Go to step", "定位阶段"), self.sync)
        bar = self.row()
        self.zones = [""] + list(INDEX)
        self.combo = ttk.Combobox(
            bar,
            values=[t("Select area", "选择区域")]
            + [k + " · " + self.zname(k) for k in INDEX],
            state="readonly",
            width=24,
        )
        self.combo.pack(side="left")
        self.combo.current(self.zones.index(self.zone))
        self.combo.bind(
            "<<ComboboxSelected>>",
            lambda _: self.move(self.zones[self.combo.current()]),
        )
        b(bar, "Client.txt" if not self.log else t("Unlink", "断开"), self.link)
        b(bar, t("Map", "地图"), self.map)
        bar = self.row()
        b(bar, "‹", lambda: self.show(self.i - 1))
        self.head = tk.Label(bar, width=29, bg=BG, fg=GOLD, anchor="w")
        self.head.pack(side="left")
        b(bar, "›", lambda: self.show(self.i + 1))
        bar = self.row()
        b(bar, "WeGame", self.fetch)
        b(bar, t("Snapshot", "查看快照"), self.snapshot)
        tk.Checkbutton(
            bar,
            text=t("Read after 10s", "延迟10秒朗读"),
            variable=self.voice,
            bg=BG,
            fg=FG,
            selectcolor=BG,
        ).pack(side="left")
        self.body = tk.Text(
            self.root,
            bg="#19242f",
            fg=FG,
            wrap="word",
            font=("Segoe UI", 11),
            padx=10,
            pady=8,
            relief="flat",
        )
        self.body.pack(fill="both", expand=True, padx=12, pady=8)
        self.sync()

    def select(self, job):
        self.job = job
        self.load()
        self.save()
        self.sync()

    def sync(self):
        self.level.set(str(self.lv()))
        self.show(match_step(self.pack, self.lv(), self.zone) if self.pack else 0)

    def show(self, i):
        t = self.t
        self.i = 0
        if self.pack:
            steps = self.pack["steps"]
            self.i = max(0, min(i, len(steps) - 1))
            s = steps[self.i]
            heading = f"{self.i + 1}/{len(steps)}  {self.pack['name']}"
            lines = [f"Lv.{s['level']}  {s['title']}"]
            if s["level"] > self.lv():
                lines.append(t("Upcoming step", "尚未到达此等级"))
            if s.get("zone") and s["zone"] != self.zone:
                lines.append(t("Preview only", "仅预览"))
            for k, zh in zip(
                ("zone", "skills", "gear", "passives", "notes"),
                ("区域", "技能", "装备", "天赋", "备注"),
            ):
                if s.get(k):
                    lines.append(t(k.title(), zh) + "  ·  " + s[k])
            if self.pack.get("source"):
                lines.append(self.pack["source"])
        else:
            heading = t("Start here", "快速开始")
            lines = [
                t("1  Pick your class and level above.", "1  在上方选择职业和等级。"),
                t(
                    "2  Import a JSON build from examples or ask your AI to convert a guide link or PDF using AGENTS.md.",
                    "2  导入 examples 里的示例 JSON，或让 AI 按 AGENTS.md 将攻略链接或 PDF 转为 JSON。",
                ),
                t(
                    "3  Link Client.txt to follow zones, or choose one manually. WeGame is optional.",
                    "3  选择 Client.txt 跟随区域，也可手选。WeGame 为可选功能。",
                ),
            ]
        self.head.config(text=heading)
        self.body.config(state="normal")
        self.body.delete("1.0", "end")
        self.body.insert("end", "\n\n".join(lines))
        self.body.config(state="disabled")

    def import_pack(self):
        p = filedialog.askopenfilename(
            initialdir=str(RESOURCES / "examples") if not self.pack else None,
            filetypes=[("JSON", "*.json")],
        )
        if not p:
            return
        try:
            d = read_pack(p)
        except Exception:  # noqa: BLE001 - UI boundary; do not expose user data
            messagebox.showerror(
                "JSON",
                self.t(
                    "Invalid build. Check AGENTS.md.", "格式错误，请参考 AGENTS.md。"
                ),
            )
            return
        if messagebox.askyesno(
            "Homeward",
            f"{d['class']} · {d['name']}\n{d['steps'][0]['title']}\n"
            + self.t(
                "Replace the active guide for this class?", "替换该职业的当前攻略？"
            ),
        ):
            write(self.home / (d["class"] + ".json"), d)
            self.job = d["class"]
            self.load()
            self.save()
            self.ui()

    def link(self):
        if self.log:
            self.log = None
        else:
            found = find_log()
            if found and messagebox.askyesno(
                "Client.txt",
                found + "\n\n" + self.t("Use this game log?", "使用这个游戏日志？"),
            ):
                self.log = found
            else:
                self.log = (
                    filedialog.askopenfilename(
                        filetypes=[("Client.txt", "*.txt")],
                        initialdir=str(Path(found).parent) if found else None,
                    )
                    or None
                )
        self.seen = ""
        self.who = ""
        self.seen_level = None
        self.save()
        self.ui()

    def tick(self):
        if self.log:
            try:
                z, names, levels = read_log(self.log)
            except OSError:
                self.log = None
                self.ui()
                self.head.config(text=self.t("Log unavailable", "日志不可读"))
            else:
                self.learn(names)
                self.follow(levels)
                if z and z != self.seen:
                    self.seen = z
                    self.move(z)
        self.root.after(1500, self.tick)

    def learn(self, names):
        new = {k: v for k, v in names.items() if k in INDEX and self.names.get(k) != v}
        if new:
            self.names.update(new)
            self.save()
            if self.cn:
                self.combo["values"] = [self.t("Select area", "选择区域")] + [
                    k + " · " + self.zname(k) for k in INDEX
                ]

    def follow(self, levels):
        """Apply the newest level-up of the first character seen in this log."""
        if not levels:
            return
        if not self.who:
            self.who = levels[-1][0]
        mine = [lv for who, lv in levels if who == self.who]
        if mine and mine[-1] != self.seen_level:
            self.seen_level = mine[-1]
            if mine[-1] != self.lv():
                self.level.set(str(mine[-1]))
                self.save()
                self.sync()

    def move(self, z):
        z = z.lower()
        self.zone = z if z in INDEX else ""
        self.combo.current(self.zones.index(self.zone))
        self.layout = 0
        self.sync()
        if self.mapwindow or INDEX.get(z, {}).get("layouts"):
            self.map()
        if self.voice.get() and self.pack and self.zone:
            self.root.after(
                10000,
                lambda p=self.pack, i=self.i: (
                    self.speak(z, i) if self.pack is p and self.i == i else None
                ),
            )

    def speak(self, z, i):
        if z != self.zone or not self.voice.get() or not self.pack:
            return
        s = self.pack["steps"][i]
        if s["level"] > self.lv() or s.get("zone") and s["zone"] != z:
            return
        try:
            import win32com.client

            self.reader = win32com.client.Dispatch("SAPI.SpVoice")
            self.reader.Speak(s["title"][:220], 17)
        except Exception:  # noqa: BLE001 - UI boundary; do not expose user data
            self.head.config(text=self.t("Voice unavailable", "系统语音不可用"))

    def map(self, inc=0):
        files = INDEX.get(self.zone, {}).get("layouts", [])
        t = self.t
        if not self.mapwindow:
            win = self.mapwindow = tk.Toplevel(self.root)
            win.attributes("-topmost", True)
            win.attributes("-alpha", 0.82)
            win.configure(bg=BG)

            def dismiss():
                win.destroy()
                self.mapwindow = None

            win.protocol("WM_DELETE_WINDOW", dismiss)
            self.pic = tk.Label(win, bg=BG, fg=FG)
            self.pic.pack()
            self.button(win, "‹", lambda: self.map(-1))
            self.button(
                win,
                t("Match in 3s · switch to game", "3 秒后匹配 · 请切回游戏"),
                self.match,
            )
            self.button(win, "›", lambda: self.map(1))
        if not files:
            self.mapwindow.title("Homeward")
            self.pic.config(image="", text=t("No reference layout", "暂无参考图"))
            return
        self.layout = (self.layout + inc) % len(files)
        with Image.open(MAPS / files[self.layout]) as im:
            im.thumbnail((350, 360))
            self.photo = ImageTk.PhotoImage(im)
        self.pic.config(image=self.photo, text="")
        self.mapwindow.title(f"{self.zone}   {self.layout + 1}/{len(files)}")

    def match(self):
        z = self.zone
        files = INDEX.get(z, {}).get("layouts", [])
        win = self.mapwindow
        if not files:
            return

        def start():
            if win != self.mapwindow or z != self.zone:
                return
            x, y = win.winfo_rootx(), win.winfo_rooty()
            rect = x, y, x + win.winfo_width(), y + win.winfo_height()

            def run():
                from shape_match import scan

                return scan(files, rect)

            def done(result):
                if win != self.mapwindow or z != self.zone:
                    return
                if result:
                    self.layout = files.index(result)
                    self.map()
                else:
                    win.title(self.t("No confident match", "未匹配，请手选"))

            self.background(run, done)

        win.title("3 s …")
        win.after(3000, start)

    def background(self, fn, done):
        task = self.pool.submit(fn)

        def check():
            if not task.done():
                self.root.after(150, check)
            else:
                done(None if task.exception() else task.result())

        check()

    def fetch(self):
        if self.pending:
            return
        t = self.t
        url = simpledialog.askstring(
            "WeGame",
            t(
                "Send a POE2 share link to WeGame for one snapshot? Paste locally:",
                "将分享码发送给 WeGame 获取一次快照？在此粘贴分享链接：",
            ),
            show="*",
            parent=self.root,
        )
        if not url:
            return
        self.pending = True
        self.head.config(text="WeGame …")

        def done(hero):
            self.pending = False
            self.sync()
            if not hero:
                messagebox.showerror(
                    "WeGame",
                    t(
                        "Check link, privacy or network.",
                        "请检查链接、分享权限或网络。",
                    ),
                )
                return
            if messagebox.askyesno(
                "WeGame",
                f"{hero['name']}  Lv.{hero['level']}\n"
                + t("Load snapshot and use this level?", "载入快照并应用该等级？"),
            ):
                self.hero = hero
                if str(hero["level"]).isdigit():
                    self.level.set(hero["level"])
                self.sync()
                self.snapshot()

        self.background(lambda: fetch_hero(url), done)

    def snapshot(self):
        h = self.hero
        if not h:
            messagebox.showinfo(
                "WeGame",
                self.t(
                    "Use WeGame to load a snapshot first.", "请先通过 WeGame 获取快照。"
                ),
            )
            return
        w = tk.Toplevel(self.root)
        w.title("WeGame · " + h["stamp"])
        w.attributes("-topmost", True)
        text = tk.Text(w, bg=BG, fg=FG, width=54, height=24, wrap="word")
        text.pack(fill="both", expand=True)
        lines = [
            h["name"] + "  Lv." + str(h["level"]),
            " / ".join(h["skills"]) or self.t("Skills unavailable", "暂无技能"),
        ]
        for slot, name, mods in h["items"]:
            lines.extend(["", slot + " · " + name, *mods])
        text.insert("end", "\n".join(lines))
        text.config(state="disabled")


def main():
    migrate()
    root = tk.Tk()
    Companion(root)
    root.mainloop()


if __name__ == "__main__":
    main()
