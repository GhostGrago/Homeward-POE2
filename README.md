<p align="center">
  <img src="docs/banner-en.jpg" alt="Homeward — your Path of Exile 2 build guide, right beside the game" width="100%">
</p>

<p align="center">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-243443?style=flat-square&logo=windows&logoColor=f7cc86">
  <img alt="Standalone x64" src="https://img.shields.io/badge/Standalone-x64-243443?style=flat-square&logo=python&logoColor=f7cc86">
  <img alt="Path of Exile 2 1.0" src="https://img.shields.io/badge/PoE2-1.0-b8833f?style=flat-square&labelColor=101720">
  <img alt="CN server 1.0 tested" src="https://img.shields.io/badge/CN%20server-1.0%20tested-b8833f?style=flat-square&labelColor=101720">
</p>

<p align="center"><b>English</b> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a></p>

**Homeward** is a small always-on-top Windows companion for Path of Exile 2. Load the build guide you already follow, and it shows the right step for your level and zone — skills, gear, passives — plus a semi-transparent reference map of the area you just entered. Everything runs locally: no account, no login, no AI subscription.

## Features

| | |
| --- | --- |
| 📜 **Your guide, step by step** | Import any guide as a small JSON pack (your AI can convert a URL or PDF for you). The panel jumps to the latest step for your level, preferring steps written for the current zone. |
| 🧭 **Automatic area & level** | Reads the game's `Client.txt` locally: the area you enter, its in-game name, and your character's level-ups. Works with the international client and the **CN 1.0 client** (《流放之路：降临》). |
| 🗺️ **Reference maps** | 301 layout images for 61 areas in **Acts 1–4**, shown in a semi-transparent window when you load in. Browse variants, or press **Match** to compare them with the map on your screen (experimental). |
| ⚔️ **All 10 classes of 1.0** | Warrior, Ranger, Huntress, Sorceress, Mercenary, Monk, Druid, Witch, Duelist, Shadow — plus a Custom slot. One active guide per class. |
| 🔊 **Optional voice** | Windows reads the step title 10 s after you enter a recognized area. |
| 🧾 **WeGame snapshot (CN, optional)** | Paste a WeGame POE2 character share inside the app for one read-only look at gear and skills. |

<table>
  <tr>
    <td align="center"><img src="docs/demo-monk.png" width="360" alt="Build panel"><br><sub>Build panel — Clearfell step at level 2</sub></td>
    <td align="center"><img src="docs/map-en.png" width="300" alt="Reference map window"><br><sub>Reference map window</sub></td>
  </tr>
</table>

## Quick start

1. **[Download Homeward-POE2.exe](https://github.com/GhostGrago/Homeward-POE2/releases/latest/download/Homeward-POE2.exe)** for Windows x64. No Python installation required. [SHA-256](https://github.com/GhostGrago/Homeward-POE2/releases/latest/download/SHA256SUMS.txt)
2. Double-click the EXE and allow a few seconds to unpack. The first **Import JSON** dialog opens the bundled examples folder.
3. Click **Client.txt**. Homeward finds the log of a running game (or a default install) and remembers it. Then import your guide with **Import JSON**.

<details>
<summary><b>Try it without the game (1 minute)</b></summary>

1. **Import JSON** → `examples/monk.json` → confirm.
2. Set level **2**, click **Go to step**, then pick area **g1_2 · Clearfell**. The Clearfell step and its map appear together.
3. Try level **10**, use the arrows to preview other steps, and click **简体中文** to switch the UI. Guide text stays in the language it was written in.

</details>

## Let your AI set it up

Paste this to an assistant that can work with files on your PC (Claude Code, Codex, …):

```text
Install https://github.com/GhostGrago/Homeward-POE2 on my Windows PC and follow its AGENTS.md.
Ask me about language, server, class, level and which guide I follow first.
Turn my guide URL or PDF into a local build pack, validate it and preview it with me.
Never ask for passwords or my WeGame share link in chat.
```

The assistant asks a few questions, prepares a build pack and validates it with the EXE and walks you through importing. Prefer to do it yourself? Copy [`examples/monk.json`](examples/monk.json) and follow the [pack format](AGENTS.md#pack-format).

## How it connects

| Source | What Homeward does |
| --- | --- |
| **Guide pack (JSON)** | Picks the newest step at or below your level, preferring a step for the current zone; otherwise a general step. No PoB import or website sync — the pack is a summary you control. |
| **Client.txt** | Auto-detected from the running game (WeGame, standalone or Steam) and remembered. Reads only the last 128 KiB: area IDs, the localized area name, and level-up lines. The first character seen after linking is followed; **Unlink** and link again to switch. |
| **Reference maps** | Opens when you enter an area with layouts. **Match** compares the visible central map once, locally, without saving screenshots. It is not live positioning. |
| **WeGame (CN only)** | Sends just the share code to WeGame for one lookup of profile, gear and skills. Nothing is saved; no passwords; no background polling. |

## Status

- **Tested with the CN 1.0 client** (launched 2026‑12‑12). CN area names are learned from your own log, so the area list shows official Simplified names (e.g. 红谷) after you visit them.
- **Maps cover Acts 1–4.** Acts 5–6 added in 1.0 have no layouts yet.
- Not included: trade price checks, loot filters, bundled third‑party guides.

<details>
<summary><b>Your data & troubleshooting</b></summary>

- Settings and active packs live in `%LOCALAPPDATA%\HomewardPOE2` (an older `GuituCommunity` folder is moved there automatically). Share links and snapshots are never written to disk.
Keep just the EXE. Preferences and imported guides live outside it. To update, close the old app and run the new EXE. Source developers can install Python 3.12 x64 with Tk and run `start.cmd`.
- No area detected? Make sure you linked the `Client.txt` of the client you are playing (WeGame and the international client keep separate logs).
- Tests: `.venv\Scripts\python.exe -m unittest discover -s tests`
- Never commit personal guides, logs or share links.

</details>

## Roadmap

- [ ] Reference layouts for Acts 5–6
- [x] One-file `.exe` release (no Python install)
- [ ] Global hotkey to show/hide the panel and map
- [ ] Remember map window position and opacity
- [ ] Continuous map matching while you explore

Ideas and bug reports are welcome in [Issues](https://github.com/GhostGrago/Homeward-POE2/issues).

## Build from source

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt pyinstaller==6.22.3
.\.venv\Scripts\python.exe build-windows.py
```

`dist/Homeward-POE2.exe` · `dist/SHA256SUMS.txt` · `Homeward-POE2.exe --licenses`

## Credits

Map layouts and area data come from [Exile-UI](https://github.com/Lailloken/Exile-UI), with index tooling adapted from [poe2-leveling-overlay](https://github.com/Lechkolion/poe2-leveling-overlay), names from [poe2-quest-helper](https://github.com/SwordFeng2003/poe2-quest-helper) and area parsing from [poe2overlay](https://github.com/maluramichael/poe2overlay) — see [notices](notices/maps-LICENSE.txt).

Independent fan project. Not affiliated with or endorsed by Grinding Gear Games or Tencent.
