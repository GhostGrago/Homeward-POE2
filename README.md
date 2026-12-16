# Guitu · POE2 Companion

English  |  [简体中文](README.zh-CN.md)

A Windows companion for Path of Exile 2. Put your own build guide beside the game, jump to the next skill or gear change by level, and see reference layouts when you enter a supported area. No account or AI subscription needed to run it.

![Monk guide, English interface](docs/demo-monk.png)

## Try it without the game

1. Install [Python for Windows](https://www.python.org/downloads/windows/) (3.12 x64 recommended, include Tcl/Tk and the Python launcher). [Download ZIP](https://github.com/GhostGrago/POE2-Companion/archive/refs/heads/main.zip) and **extract** it.
2. Double-click **start.cmd**. First launch creates a local virtual environment and downloads dependencies from PyPI. Keep the console open.
3. Click **Import JSON** → **examples/monk.json**, confirm, enter level **2**, click **Go to step**, then select **g1_2**. You should see the Clearfell step and a map. Try level 10 with the area cleared.
4. Click **简体中文** to change the UI. Guide text stays in its original language. Use the arrows to preview other steps.

## Ask your AI to install and connect a build

Copy this to an assistant with local file access:

> Install https://github.com/GhostGrago/POE2-Companion on my Windows PC. Follow AGENTS.md. Ask my preferences first, help turn my guide URL or PDF into a local pack, validate it and preview it with me. Never request credentials or my WeGame share in chat.

**Without AI:** adapt [the example](examples/monk.json), using the [pack format](AGENTS.md#pack-format), then import your JSON. One active guide per class, including Custom. Keep your originals to switch back. Class labels are profile slots, not a roster of released classes. The two examples are demonstrations, not season builds.

## What connects to what?

| Input | Behavior |
| --- | --- |
| Guide JSON | Latest eligible level step for the current zone, then a general step; otherwise preview the first. Update level manually or from a snapshot. No direct PoB or automatic website sync. |
| Client.txt | Select the game's logs/Client.txt each session. Reads the last 128 KiB locally for area IDs, not character levels. Use the dropdown if your log format differs. |
| Map | Semi-transparent, separate reference window. Browse variants or press **Match** and return to the game with the central map visible within 3 seconds. Experimental: compares visible screen edges locally once; no saved captures or live GPS. Move other windows out of the way. |
| Read after 10s | Optional Windows system voice reads the step title after a recognized area change. Voice language depends on your system. |
| WeGame (optional, CN) | Click **WeGame** and paste the full HTTPS POE2 character share locally. The app sends the share code to WeGame for a single profile, gear and optional skill lookup. Confirm the character before applying its level. **Snapshot** reopens that result. Repeat to refresh; timestamp is retrieval time, not guaranteed game freshness. No passwords, no background polling. |

**Community preview:** no bundled third-party guides, live trade prices, loot valuation or custom voice packs. WeGame permissions and service changes can affect imports. Manual mode works offline after installation.

## Local data and troubleshooting

Preferences and active packs live under `%LOCALAPPDATA%\GuituCommunity`. Share links and snapshots are not saved by the app. Clear your clipboard after pasting. Close the app and back up this folder before resetting it. Never commit personal guides or logs.

If startup fails, run `start.cmd` in a terminal and check Python/Tk and internet access. For tests: `.venv\Scripts\python.exe -m unittest discover -s tests`. See [map credits and licenses](notices/maps-LICENSE.txt) and [area parsing attribution](notices/poe2overlay-LICENSE.txt). Independent fan project, not affiliated with Grinding Gear Games or Tencent.
