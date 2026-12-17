"""Portable build packs. No scripts, templates, remote loaders or account data."""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

RESOURCES = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
DATA = Path(os.environ.get("LOCALAPPDATA", Path.home()))
HOME = DATA / "HomewardPOE2"
LEGACY_HOME = DATA / "GuituCommunity"  # folder name before the rename


def migrate(home=HOME, legacy=LEGACY_HOME):
    """Move settings from the pre-rename folder once; never overwrite."""
    if legacy.is_dir() and not home.exists():
        try:
            legacy.rename(home)
        except OSError:
            pass
    return home


# The ten classes playable in 1.0 (CN server 《流放之路：降临》 1.0: 2026-12-12).
CLASSES = {
    "Warrior": "战士",
    "Ranger": "游侠",
    "Witch": "女巫",
    "Sorceress": "女术士",
    "Mercenary": "佣兵",
    "Monk": "武僧",
    "Huntress": "女猎手",
    "Druid": "德鲁伊",
    "Duelist": "决斗者",
    "Shadow": "暗影",
    "Custom": "自定义",
}
FIELDS = ("title", "skills", "gear", "passives", "notes", "zone")


def check_url(value):
    p = urlsplit(value)
    if (
        p.scheme != "https"
        or not p.hostname
        or p.username
        or p.password
        or any(ch.isspace() or ch in '\\<>"' for ch in value)
        or "wegame.com.cn" in p.hostname.lower()
    ):
        raise ValueError("Use a public HTTPS guide URL, not a character share.")
    return value


def validate(d):
    if (
        not isinstance(d, dict)
        or set(d) - {"version", "class", "name", "source", "steps"}
        or type(d.get("version")) is not int
        or d.get("version") != 1
    ):
        raise ValueError("Expected a v1 build pack.")
    if (
        not isinstance(d.get("class"), str)
        or d.get("class") not in CLASSES
        or not isinstance(d.get("name"), str)
        or not 1 <= len(d["name"].strip()) <= 100
    ):
        raise ValueError("Invalid class or build name.")
    if "source" in d and not isinstance(d["source"], str):
        raise ValueError("Invalid URL")
    if d.get("source"):
        check_url(d["source"])
    if not isinstance(d.get("steps"), list) or not 1 <= len(d["steps"]) <= 200:
        raise ValueError("Expected 1–200 steps.")
    last = 0
    for i, s in enumerate(d["steps"], 1):
        if not isinstance(s, dict) or set(s) - set(FIELDS) - {"level"}:
            raise ValueError(f"Invalid step {i}.")
        v = s.get("level")
        if type(v) != int or not max(1, last) <= v <= 100:
            raise ValueError(f"Check step {i}: ascending levels 1–100.")
        last = v
        for k in FIELDS:
            x = s.get(k, "")
            if not isinstance(x, str) or len(x) > 4000 or "\0" in x:
                raise ValueError(f"Check step {i}: {k}.")
        if not s.get("title", "").strip():
            raise ValueError(f"Missing title: {i}")
    return d


def read_pack(file):
    p = Path(file)
    if p.stat().st_size > 2_000_000:
        raise ValueError("Pack too large.")
    return validate(json.loads(p.read_text("utf-8-sig")))


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), "utf8")
    tmp.replace(path)


def match_step(pack, level, zone=""):
    eligible = [i for i, x in enumerate(pack["steps"]) if x["level"] <= level]
    specific = [i for i in eligible if zone and pack["steps"][i].get("zone") == zone]
    general = [i for i in eligible if not pack["steps"][i].get("zone")]
    return (specific or general or [0])[-1]


def extract(path):
    p = Path(path)
    if p.stat().st_size > 25_000_000:
        raise ValueError("File >25 MB")
    if p.suffix.lower() == ".pdf":
        from pypdf import PdfReader

        pdf = PdfReader(p)
        if pdf.is_encrypted or len(pdf.pages) > 120:
            raise ValueError("Encrypted or >120 pages")
        text = "\n\n".join(
            f"[{i}] {page.extract_text() or ''}" for i, page in enumerate(pdf.pages, 1)
        )
        if not re.sub(r"\[\d+\]", "", text).strip():
            raise ValueError("Scanned PDF: supply OCR text.")
    elif p.suffix.lower() in (".md", ".txt"):
        text = p.read_text("utf-8-sig")
    else:
        raise ValueError("Expected .pdf, .md or .txt")
    if not text.strip() or len(text) > 800000:
        raise ValueError("Empty or >800k characters")
    return text


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["validate", "extract"])
    parser.add_argument("path", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.action == "validate":
        pack = read_pack(args.path)
        print("OK", pack["class"], len(pack["steps"]), "steps")
    else:
        if not args.out:
            parser.error("provide --out private/guide.txt")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf8") as stream:
            stream.write(extract(args.path))
        print("Text extracted locally.")
