"""Export every fault kept, with how it is known, to results/ and write the counts used by REPORT.md.

Sources of faults:
* data/triage.jsonl         mechanical candidates (build/candidates.jsonl) judged on a reading; proved in Lean where
                            the structure certifies them (NzLaw/Faults.lean)
* data/titles_triage.jsonl  enactments named as current that are repealed, revoked or misnamed, from their official
                            status on legislation.govt.nz (data/act_status.json), judged in context
* data/reading_faults.jsonl faults found in a first reading and confirmed by an independent second reading and a
                            review against the official words

Outputs: results/faults.csv, results/faults.jsonl, results/markup.csv (faults in the official XML's hyperlinks, which
are not faults in the law), results/summary.json.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from check import cite  # noqa: E402

COLS = ["id", "family", "kind", "basis", "severity", "citation", "official_url", "words", "target_citation",
        "explanation", "fix", "source", "lean_decl"]


def main() -> None:
    corpus = {c["key"]: c for c in json.loads((ROOT / "corpus.json").read_text())}
    insts = {k: json.loads((ROOT / "build" / f"{k}.json").read_text()) for k in corpus}
    for d in insts.values():
        d["U"] = {u["uid"]: u for u in d["units"]}
    cands = {c["cid"]: c for c in map(json.loads, open(ROOT / "build" / "candidates.jsonl"))}
    lean = (ROOT / "NzLaw" / "Faults.lean").read_text()

    def url(inst: str, uid: str, path: str = "") -> str:
        u = insts[inst]["U"].get(uid)
        base = f"https://www.legislation.govt.nz/{corpus[inst]['path']}/en/latest/"
        xid = None
        if u:
            xid = u.get("xml_id")
            for s in u["subs"]:
                if s["path"] == path and s.get("xml_id"):
                    xid = s["xml_id"]
        return base + (f"#{xid}" if xid else "")

    def words_at(inst: str, uid: str, path: str) -> str:
        u = insts[inst]["U"][uid]
        if not path:
            return u["text"]
        return next(s["text"] for s in u["subs"] if s["path"] == path)

    rows, markup = [], []
    for t in map(json.loads, open(ROOT / "data" / "triage.jsonl")):
        c = cands[t["cid"]]
        if t["v"] == "markup":
            markup.append({"id": t["cid"], "citation": c["citation"], "official_url": url(c["inst"], c["uid"], c["path"]),
                           "words": c["words"], "target": c.get("target", ""), "explanation": t["why"]})
            continue
        if t["v"] != "fault":
            continue
        decl = f"NzLaw.Faults.«f_{t['cid']}»"
        proved = f"«f_{t['cid']}»" in lean and f"basis := .proved" in lean.split(f"«f_{t['cid']}» : Fault")[1][:400]
        rows.append({"id": t["cid"], "family": t["family"], "kind": t["kind"],
                     "basis": "proved" if proved else "mechanical", "severity": t.get("sev", ""),
                     "citation": c["citation"], "official_url": url(c["inst"], c["uid"], c["path"]),
                     "words": c["words"] if c["check"] != "parens" else words_at(c["inst"], c["uid"], c["path"]),
                     "target_citation": c.get("target", ""), "explanation": t["why"], "fix": t.get("fix", ""),
                     "source": f"check {c['check']}, judged on a reading of the words", "lean_decl": decl})
    for t in map(json.loads, open(ROOT / "data" / "titles_triage.jsonl")):
        if t["v"] != "fault":
            continue
        d = insts[t["inst"]]
        w = words_at(t["inst"], t["uid"], t["path"])
        first = t["named"].split(";")[0].strip()
        i = w.find(first)
        rows.append({"id": t["id"], "family": t["family"], "kind": t["kind"], "basis": "mechanical",
                     "severity": t["sev"], "citation": cite(d, t["uid"], t["path"]),
                     "official_url": url(t["inst"], t["uid"], t["path"]),
                     "words": w[max(0, i - 120): i + len(first) + 40] if i >= 0 else w[:200],
                     "target_citation": t["named"], "explanation": t["why"], "fix": "",
                     "source": "official record: the enactment's status on legislation.govt.nz, judged in context",
                     "lean_decl": ""})
    rp = ROOT / "data" / "reading_faults.jsonl"
    if rp.exists():
        for f in map(json.loads, open(rp)):
            rows.append({"id": f["id"], "family": f["family"], "kind": f["kind"], "basis": "reading",
                         "severity": f["severity"], "citation": f["citation"],
                         "official_url": url(f["inst"], f["uid"], f["path"]), "words": f["words"],
                         "target_citation": f.get("other", ""), "explanation": f["why"], "fix": f.get("fix", ""),
                         "source": "first reading, confirmed by an independent second reading and a review",
                         "lean_decl": f"NzLaw.Faults.«f_{f['id']}»"})
    order = {"logic": 0, "reference": 1, "wording": 2, "outdated": 3, "numbering": 4}
    sev = {"high": 0, "medium": 1, "low": 2, "": 3}
    rows.sort(key=lambda r: (order[r["family"]], sev[r["severity"]], r["citation"]))
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    with open(out / "faults.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    with open(out / "faults.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(out / "markup.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "citation", "official_url", "words", "target", "explanation"])
        w.writeheader()
        w.writerows(markup)
    refs = [json.loads(l) for l in open(ROOT / "build" / "refs.jsonl")]
    summary = {
        "corpus": {k: {"title": insts[k]["title"], "as_at": insts[k]["as_at"],
                       "units_in_force": sum(1 for u in insts[k]["units"] if u["status"] == "inForce"
                                             and not u.get("superseded_number")),
                       "subdivisions": sum(len(u["subs"]) for u in insts[k]["units"])} for k in corpus},
        "references": dict(Counter(r["status"] for r in refs)),
        "faults": len(rows),
        "by_family": dict(Counter(r["family"] for r in rows)),
        "by_kind": dict(Counter(f"{r['family']}/{r['kind']}" for r in rows)),
        "by_basis": dict(Counter(r["basis"] for r in rows)),
        "by_severity": dict(Counter(r["severity"] for r in rows)),
        "markup": len(markup),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: summary[k] for k in ("faults", "by_family", "by_basis", "by_severity", "markup")}),
          file=sys.stderr)


if __name__ == "__main__":
    main()
