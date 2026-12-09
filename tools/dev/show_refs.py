"""Developer aid: print references of given statuses with their context."""
import json, sys
from pathlib import Path
B = Path(__file__).resolve().parents[2] / "build"
R = [json.loads(l) for l in open(B / "refs.jsonl")]
I = {}
for f in B.glob("*.json"):
    d = json.loads(f.read_text()); I[d["key"]] = {u["uid"]: u for u in d["units"]}
def ctx(r, w=90):
    u = I[r["inst"]][r["uid"]]
    t = u["text"] if not r["path"] else next((s["text"] for s in u["subs"] if s["path"] == r["path"]), "")
    i = max(t.find(r["words"]), 0); return t[max(0, i - w):i + len(r["words"]) + w]
sts = sys.argv[1].split(","); lim = int(sys.argv[2]) if len(sys.argv) > 2 else 60
skip_hist = "--nohist" in sys.argv
for st in sts:
    rs = [r for r in R if r["status"] == st and not (skip_hist and r["historic"])]
    print(f"\n######## {st} {len(rs)}")
    for r in rs[:lim]:
        print(f"{r['inst']}:{r['uid']}/{r['path']} [{r['words']}] -> {r.get('t_inst')}:{r.get('t_uid')}/{r.get('t_path')} {r.get('alts','')} {r.get('how','')} hist={r['historic']}\n      …{ctx(r)}…")
