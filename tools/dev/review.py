"""Print every confirmed reading finding beside the official words, for a human (or the orchestrator) to review.

    uv run python tools/dev/review.py [group ...]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIRST, VERIFY = ROOT / "build/readings/first", ROOT / "build/readings/verify"


def unit_text(inst: str, uid: str) -> str:
    d = json.load(open(ROOT / "build" / f"{inst}.json"))
    u = next((u for u in d["units"] if u["uid"] == uid), None)
    if not u:
        return f"  <no unit {inst}:{uid}>"
    lines = [f"  [{u['uid']}] {u.get('heading','')}  status={u.get('status')}"]
    if u.get("text"):
        lines.append(f"    () {u['text']}")
    for s in u.get("subs", []):
        lines.append(f"    ({s['path']}) {s.get('text','')}")
    return "\n".join(lines)


groups = sys.argv[1:] or sorted(p.stem for p in VERIFY.glob("*.jsonl"))
for g in groups:
    first = [json.loads(l) for l in open(FIRST / f"{g}.jsonl") if l.strip()]
    for v in (json.loads(l) for l in open(VERIFY / f"{g}.jsonl") if l.strip()):
        f = first[v["n"] - 1]
        mark = "CONFIRMED" if v["v"] == "confirmed" else "rejected"
        print(f"\n=== {g} #{v['n']} {mark}: {f['citation']}  {f['kind']}->{v['kind']} sev={v['severity']}")
        if v["v"] != "confirmed" and "--all" not in sys.argv:
            print(f"  verifier: {v['why']}")
            continue
        print(f"  words: {f['words']!r}")
        print(f"  claim: {f['why']}")
        print(f"  fix:   {f.get('fix')}")
        if f.get("other"):
            print(f"  other: {f['other']}: {f.get('other_words')!r}")
        print(f"  verifier: {v['why']}")
        if "--text" in sys.argv:
            print(unit_text(f["inst"], f["uid"]))
