"""Compare visible central map edges with local Atlas reference silhouettes."""

from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageGrab

from builds import RESOURCES

FOLDER = RESOURCES / "maps"


def foreground():
    import psutil
    import win32gui as gui
    import win32process

    try:
        h = gui.GetForegroundWindow()
        if not h or psutil.Process(
            win32process.GetWindowThreadProcessId(h)[1]
        ).name().lower() not in (
            "pathofexile_x64.exe",
            "pathofexile.exe",
            "pathofexile_x64steam.exe",
        ):
            return
        _, _, w, ht = gui.GetClientRect(h)
        if w >= 800 and ht >= 450:
            return (h, *gui.ClientToScreen(h, (0, 0)), w, ht)
    except Exception:  # noqa: BLE001 - fail closed if focus is uncertain
        return


def edges(rgb):
    h, w = rgb.shape[:2]
    # Lavender walls; reject bright quest icons, blue fog boundaries, terrain and HUD.
    r, g, b = cv2.split(rgb)
    mask = cv2.inRange(rgb, (49, 43, 72), (202, 196, 246))
    mask &= cv2.inRange(cv2.subtract(b, g), 14, 71)
    mask &= cv2.inRange(cv2.subtract(b, r), 10, 60)
    mask &= cv2.inRange(cv2.absdiff(r, g), 0, 15)
    mask[int(h * 0.81) :] = 0
    mask[:, int(0.87 * w) :] = 0
    mask[:, : int(0.13 * w)] = 0
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    _n, groups, stats, _ = cv2.connectedComponentsWithStats(mask)
    length = stats[:, 2:4].max(axis=1)
    use = (length >= max(20, h // 40)) & (stats[:, 4] >= length * 0.75)
    use[0] = False
    return use[groups].astype("uint8")


def capture(exclude=None):
    rect = foreground()
    if not rect:
        return None
    _hwnd, x, y, w, h = rect
    frame = np.array(
        ImageGrab.grab((x, y, x + w, y + h), all_screens=True).convert("RGB")
    )
    if foreground() != rect:
        return None
    if exclude:
        l, t, r, b = exclude
        frame[max(0, t - y) : max(0, b - y), max(0, l - x) : max(0, r - x)] = 0
    return edges(frame)


@lru_cache(maxsize=40)
def reference(name):
    if Path(name).name != name:
        raise ValueError(name)
    with Image.open(FOLDER / name) as im:
        a = np.array(im.convert("RGB"))
    wall = (a.min(axis=2) > 128).astype("uint8")
    wall[:5] = wall[-5:] = 0
    wall[:, :5] = wall[:, -5:] = 0
    r, g, b = cv2.split(a)
    symbol = (
        ((r > 24) & (g < 19) & (b > 30)) | ((r > 48) & (g > 44) & (b < 18))
    ).astype("uint8")
    wall[cv2.dilate(symbol, np.ones((13, 13), np.uint8)) != 0] = 0
    return wall


def compact(mask, w):
    return (
        cv2.resize(
            mask.astype("float32"),
            (w, round(mask.shape[0] * w / mask.shape[1])),
            interpolation=cv2.INTER_AREA,
        )
        > 0.017
    ).astype("float32")


def proximity(m):
    dist = cv2.distanceTransform((1 - m).astype("uint8"), cv2.DIST_L2, 3)
    return np.exp(-0.5 * (dist / 1.7) ** 2)


def corr(a, b):
    return cv2.matchTemplate(a, b, cv2.TM_CCORR)


def rank(mask, files):
    if mask is None:
        return []
    live = compact(mask, 160)
    y, x = np.where(live)
    if x.size < 200 or np.ptp(x) < 40 or np.ptp(y) < 25 or x.size > live.size * 0.28:
        return []

    pad = 112
    field = np.pad(live, pad)
    blurred = proximity(field)
    visible = np.pad(np.ones_like(live), pad)
    candidates = []
    for f in files:
        ref = reference(f)
        best = (0.0, 0, 0, 0)
        for width in (64, 76, 88, 100, 112, 124, 136, 148, 160, 176, 192, 208):
            shape = compact(ref, width)
            if shape.sum() < 105 or shape.shape[0] > field.shape[0]:
                continue
            partial = corr(blurred, shape)
            n = corr(visible, shape)
            hits = corr(field, proximity(shape))
            # Prefer evidence on both sides. A tiny corner match is insufficient.
            score = (partial + hits) / (live.sum() + n + 1)
            score[(n < shape.sum() * 0.45) | (n < live.sum() * 0.27)] = 0
            _, s, _, loc = cv2.minMaxLoc(score)
            if s > best[0]:
                best = (round(s, 4), width, loc[0] - pad, loc[1] - pad)
        candidates.append((best[0], f, *best[1:]))
    return sorted(candidates, reverse=True)


def winner(scores):
    if len(scores) < 2:
        return None
    first, second = scores[:2]
    if first[0] < 0.50 or first[0] - second[0] < 0.045:
        return None
    return first[1]


def scan(files, exclude=None):
    mask = capture(exclude)
    if mask is None:
        return None
    return winner(rank(mask, files))
