"""Developer aid: each candidate with the words of the citing subdivision and of what it cites."""
import json, re, sys
from pathlib import Path
B = Path(__file__).resolve().parents[2] / "build"
I = {}
for f in B.glob("*.json"):
    d = json.loads(f.read_text()); I[d["key"]] = d; d["U"] = {u["uid"]: u for u in d["units"]}
def words(k, uid, path):
    u = I[k]["U"].get(uid)
    if not u: return "(no such unit)"
    if not path: return f"[{u['status']}] {u['heading']}: {u['text'][:500]}"
    s = next((s for s in u["subs"] if s["path"] == path), None)
    return f"[{u['status']}/{s['status'] if s else '-'}] {u['heading']}: {(s or {}).get('text','(no such subdivision)')[:500]}"
def parse_cite(c):
    m = re.match(r"(\w+) (.*)$", c)
    return m.group(1).lower(), m.group(2)
checks = sys.argv[1].split(",")
hist = "--hist" in sys.argv
for line in open(B / "candidates.jsonl"):
    c = json.loads(line)
    if c["check"] not in checks or (c.get("historic") and not hist): continue
    print(f"\n### {c['cid']} {c['check']} {c['citation']}  [{c['words']}]  -> {c.get('target','')}  hist={c.get('historic')}")
    print("   CITING:", words(c["inst"], c["uid"], c["path"]))
    u = I[c["inst"]]["U"].get(c["uid"])
    if c["path"] and "/" in c["path"]:
        print("   LEAD:  ", words(c["inst"], c["uid"], c["path"].rsplit("/",1)[0])[:300])
    print("   WHY:   ", c["why"])
