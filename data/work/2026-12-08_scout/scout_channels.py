import json
import sys
sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import ytdlp

channels = [
    ("T1 Official", "https://www.youtube.com/@SKTT1/videos"),
    ("LCK Official", "https://www.youtube.com/@LCK/videos"),
    ("HLE Official", "https://www.youtube.com/@HLE_Official/videos"),
    ("GenG Official", "https://www.youtube.com/@GenGesports/videos"),
    ("DK Official", "https://www.youtube.com/@DplusKIA_LoL/videos"),
    ("NS RedForce", "https://www.youtube.com/@NSRedForce/videos"),
]
out = {}
for label, url in channels:
    r = ytdlp(["--flat-playlist", "--playlist-end", "8", "--dump-json", url], timeout=45)
    print(f"=== {label} ===")
    items = []
    if r.returncode != 0:
        print("  ERR:", (r.stderr or "")[:140])
        continue
    for line in (r.stdout or "").splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        vid = d.get("id")
        vc = d.get("view_count") or 0
        dur = d.get("duration") or 0
        title = d.get("title") or ""
        items.append({"id": vid, "views": vc, "dur": dur, "title": title})
        print(f"  {vid}  views={vc:>8}  dur={dur:>5}s  {title[:62]}")
    out[label] = items

with open(r"d:\Projects\lol-shorts-agent\data\work\2026-12-08_scout\channels_1208.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("SAVED channels_1208.json")
