"""One user-requested snapshot. Share links stay in memory."""

import json
import re
import time
from urllib.parse import unquote, urlsplit


def wegame_share_code(url):
    parts = urlsplit(url.strip())
    if (
        parts.scheme != "https"
        or parts.netloc.lower() not in {"www.wegame.com.cn", "wegame.com.cn"}
        or parts.path != "/helper/poe2/"
    ):
        raise ValueError()
    path = unquote(parts.fragment.partition("?")[0].partition("&")[0])
    m = re.fullmatch(r"/share/([A-Za-z0-9_=-]{16,256})/?", path)
    if not m:
        raise ValueError()
    return m[1]


def wg_post(op, payload):
    import urllib.request as u

    class NoRedirect(u.HTTPRedirectHandler):
        def redirect_request(self, *a):
            return None

    origin = "https://www.wegame.com.cn"
    req = u.Request(
        origin + "/api/v1/wegame.pallas.poe2.Profile/" + op,
        json.dumps(payload).encode(),
        {
            "Content-Type": "application/json",
            "Origin": origin,
            "Referer": origin + "/helper/poe2/",
            "User-Agent": "GuituCommunity/0.1",
        },
    )
    with u.build_opener(NoRedirect).open(req, timeout=8) as r:
        b = r.read(4000001)
    if len(b) > 4000000:
        raise ValueError()
    d = json.loads(b)
    if (d.get("result") or {}).get("error_code") not in (None, 0):
        raise ValueError()
    return d


def plain(x):
    return re.sub(r"\[(?:[^|\]]*\|)?([^\]]+)\]", r"\1", str(x or ""))[:300]


def fetch_hero(url, post=wg_post):
    token = wegame_share_code(url)
    if not token:
        raise ValueError()
    req = {"share_code": token, "area": 0, "from_src": "poe2_helper"}
    role = post("GetRoleInfo", req)["role"]
    if not role.get("name") or not role.get("role_id"):
        raise ValueError()
    req["role_id"] = role["role_id"]
    items = []
    for eq in post("GetEquipments", req)["equipments"]:
        mods = []
        for p in eq.get("properties") or []:
            vals = [
                plain(v[0]) for v in p.get("values") or [] if isinstance(v, list) and v
            ]
            if vals:
                mods.append(plain(p.get("name")) + "：" + " ".join(vals))
        for key in ("implicit", "explicit", "rune", "enchant", "crafted", "fractured"):
            for line in eq.get(key + "Mods") or []:
                mods.append(
                    plain(line.get("description") if isinstance(line, dict) else line)
                )
        items.append(
            [
                plain(eq.get("inventoryId")),
                plain(eq.get("name"))
                + " "
                + plain(eq.get("baseType") or eq.get("typeLine")),
                mods,
            ]
        )
    if not items:
        raise ValueError()
    try:
        skills = [
            plain(x.get("baseType") or x.get("typeLine") or x.get("name"))
            for x in post("GetSkills", req)["skills"]
        ]
    except (OSError, KeyError, ValueError, TypeError, AttributeError):
        skills = []
    return {
        "name": plain(role.get("name")),
        "level": role.get("level"),
        "items": items,
        "skills": skills,
        "stamp": time.strftime("%Y-%m-%d %H:%M"),
    }
