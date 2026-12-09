"""Developer aid: print a unit (or some of its subdivisions) of an instrument: show.py era s100 [prefix]"""
import json, sys
from pathlib import Path
B = Path(__file__).resolve().parents[2] / "build"
d = json.loads((B / f"{sys.argv[1]}.json").read_text())
for uid in sys.argv[2].split(","):
    pre = sys.argv[3] if len(sys.argv) > 3 else ""
    for u in d["units"]:
        if u["uid"] == uid or u["uid"].startswith(uid + "@"):
            print(f"== {d['key']} {u['uid']} [{u['status']}] {u['heading']} :: {u['text'][:600]}")
            for s in u["subs"]:
                if s["path"].startswith(pre):
                    print(f"   ({s['path']}) [{s['status']}] {s['text'][:400]}")
