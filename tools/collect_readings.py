"""Collect the reading faults: first readings confirmed by an independent second reading, then the orchestrator's review.

    uv run python tools/collect_readings.py

Reads build/readings/first/<group>.jsonl and build/readings/verify/<group>.jsonl, applies data/reading_review.json
(the review: per-finding decisions keyed "<citation>|<first-reading kind>", each {"keep": bool, "kind"?, "severity"?,
"why"?, "note"?}), checks mechanically that every kept finding's quoted words occur in the cited unit, and writes
data/reading_faults.jsonl. A finding the review does not mention keeps the second reading's kind and severity.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIRST, VERIFY = ROOT / "build/readings/first", ROOT / "build/readings/verify"
FAMILY = {k: "reference" for k in ("danglingRef", "refToInactive", "wrongReference")} | \
         {k: "wording" for k in ("wrongWord", "missingWord", "extraWord", "punctuation", "figureSlip")} | \
         {k: "logic" for k in ("contradiction", "gap", "impossibleRule", "circular", "conflictingDefinition",
                               "invertedRule")} | \
         {k: "outdated" for k in ("expired", "staleName")}


def norm(s: str) -> str:
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("—", "-").replace("–", "-")
    return re.sub(r"\s+", " ", s).strip()


def unit_words(inst: str, uid: str) -> str | None:
    d = json.load(open(ROOT / "build" / f"{inst}.json"))
    u = next((u for u in d["units"] if u["uid"] == uid), None)
    if u is None:
        return None
    return " ".join([u.get("text", "")] + [s.get("text", "") for s in u.get("subs", [])])


def main() -> None:
    review = json.loads((ROOT / "data/reading_review.json").read_text()) \
        if (ROOT / "data/reading_review.json").exists() else {}
    out, n_conf, n_rej, n_drop, bad = [], 0, 0, 0, []
    used = set()
    for vp in sorted(VERIFY.glob("*.jsonl")):
        first = [json.loads(l) for l in open(FIRST / vp.name) if l.strip()]
        for v in (json.loads(l) for l in open(vp) if l.strip()):
            f = first[v["n"] - 1]
            if v["v"] != "confirmed":
                n_rej += 1
                continue
            n_conf += 1
            key = f"{f['citation']}|{f['kind']}"
            r = review.get(key, {})
            used.add(key)
            if r.get("keep") is False:
                n_drop += 1
                continue
            kind = r.get("kind", v["kind"])
            uw = unit_words(f["inst"], f["uid"])
            # words quoted across list items may carry the items' own separators; check each piece of 12+ chars
            pieces = [p for p in re.split(r"\s*(?:—|…|\.\.\.)\s*", f["words"]) if len(p) >= 12] or [f["words"]]
            if uw is None or not all(norm(p) in norm(uw) for p in pieces):
                bad.append(f"{f['citation']}: words not found in {f['inst']}:{f['uid']}")
            out.append({"id": hashlib.sha1(f"{f['citation']}|{kind}|{f['words']}".encode()).hexdigest()[:12],
                        "inst": f["inst"], "uid": f["uid"], "path": f.get("path", ""), "citation": f["citation"],
                        "family": FAMILY[kind], "kind": kind, "words": f["words"], "other": f.get("other", ""),
                        "why": r.get("why", f["why"]), "fix": f.get("fix", ""),
                        "severity": r.get("severity", v["severity"]), "second_reading": v["why"],
                        "review_note": r.get("note", ""), "group": vp.stem})
    for k in set(review) - used:
        bad.append(f"review entry matches no confirmed finding: {k}")
    with open(ROOT / "data/reading_faults.jsonl", "w") as fh:
        for row in out:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"confirmed {n_conf}, rejected {n_rej}; dropped on review {n_drop}; kept {len(out)}", file=sys.stderr)
    for b in bad:
        print("PROBLEM:", b, file=sys.stderr)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
