import json, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools")
from common import ytdlp
QS = sys.argv[1:]
def run(q):
    r = ytdlp(["--flat-playlist", "-J", f"ytsearch8:{q}"], timeout=150)
    try:
        d = json.loads(r.stdout)
    except Exception:
        return q, [("ERR", r.stderr[-200:])]
    return q, [(e.get("id"), e.get("channel") or e.get("uploader"), e.get("duration"), (e.get("title") or "")[:80]) for e in d.get("entries", [])]
with ThreadPoolExecutor(6) as ex:
    for q, rows in ex.map(run, QS):
        print("##", q)
        for row in rows:
            print("  ", row)
