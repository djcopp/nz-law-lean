"""Write REPORT.md from results/ and the reading files.

    uv run python tools/report.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAM_ORDER = ["logic", "reference", "wording", "outdated", "numbering"]
FAM_TITLE = {"logic": "Logic: read as meant, does the law work?",
             "reference": "Reference: does the citation lead where it should?",
             "wording": "Wording: slips whose meaning is still clear",
             "outdated": "Outdated: overtaken by later events",
             "numbering": "Numbering"}


def esc(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ")


def main() -> None:
    summ = json.loads((ROOT / "results/summary.json").read_text())
    rows = [json.loads(l) for l in open(ROOT / "results/faults.jsonl")]
    rejected = []
    for vp in sorted((ROOT / "build/readings/verify").glob("*.jsonl")):
        first = [json.loads(l) for l in open(ROOT / "build/readings/first" / vp.name) if l.strip()]
        for v in (json.loads(l) for l in open(vp) if l.strip()):
            if v["v"] != "confirmed":
                rejected.append((first[v["n"] - 1], v))
    n_first = sum(1 for p in (ROOT / "build/readings/first").glob("*.jsonl") for l in open(p) if l.strip())

    L = []
    w = L.append
    w("# Logic faults in New Zealand employment legislation\n")
    w("A replication, for New Zealand, of Lexifina's method for US law (<https://lexifina.com/blog/logical-errors-in-us-law>): "
      "the official text formalised in Lean 4, the structure and every internal cross-reference proved against it, "
      "mechanical checks of the structure, and an LLM reading of every provision for logic faults, kept only when an "
      "independent second reading confirms it. Results use the same family / kind / basis taxonomy.\n")
    w("## Corpus\n")
    w("Official XML from the Parliamentary Counsel Office (legislation.govt.nz), as in force at the dates shown.\n")
    w("| Instrument | As at | Units in force | Subdivisions |\n|---|---|---:|---:|")
    for k, c in summ["corpus"].items():
        w(f"| {c['title']} | {c['as_at'] if c['as_at'] != 'nulldate' else 'as made'} | {c['units_in_force']} | {c['subdivisions']} |")
    r = summ["references"]
    w(f"\nInternal and cross-instrument references parsed: {sum(r.values())}. Resolved and proved in Lean: {r['ok']}; "
      f"to other enactments (not checked): {r['external']}; to repealed provisions: {r['inactive']} (most in "
      f"transitional provisions, where that is intended); unresolved by the grammar: {r['unresolved']}.\n")

    w("## Results\n")
    w(f"**{summ['faults']} faults**: {summ['by_basis']['proved']} proved in Lean, {summ['by_basis']['mechanical']} "
      f"mechanical, {summ['by_basis']['reading']} from reading. Severity: {summ['by_severity'].get('medium', 0)} medium, "
      f"{summ['by_severity'].get('low', 0)} low, none high. Plus {summ['markup']} markup errors in the official XML "
      f"(links that disagree with the words), listed separately.\n")
    w("| Family | Faults | Kinds |\n|---|---:|---|")
    for f in FAM_ORDER:
        if f in summ["by_family"]:
            kinds = ", ".join(f"{k.split('/')[1]} {n}" for k, n in summ["by_kind"].items() if k.startswith(f + "/"))
            w(f"| {f} | {summ['by_family'][f]} | {kinds} |")
    w("\n**Basis.** *proved*: the kernel checks evidence from the official structure (`Evidence.check` by `decide`): "
      "a cited provision that does not exist, is repealed, sits one level down, or a misprinted `l` for `1`, or "
      "unbalanced parentheses. *mechanical*: found by a structural check or the official status of a named enactment, "
      "judged on the words. *reading*: found by reading, confirmed by a second, independent reading, then reviewed. "
      "Lean records every fault (`NzLaw/Faults.lean`) but certifies only the proved ones.\n")

    w("### Reading: how it ran\n")
    w(f"The 17 instruments were cut into 23 reading groups (~70k characters each, with the interpretation section). A "
      f"fresh model instance read each group against `tools/reading/first.md` and reported {n_first} possible faults. A "
      f"different fresh instance re-read each report against the full text under `tools/reading/verify.md`, told to "
      f"reject anything it could not confirm itself and to look for saving readings; it confirmed "
      f"{n_first - len(rejected)} and rejected {len(rejected)}. I then read every confirmed report with its second "
      f"reading, and checked the official text myself, with the provisions it cites, for every logic fault and six others "
      f"(ERA ss 69N, 137, 207, 217, sch 1B cl 20, sch 3 cl 15: 19 reports in all); the collector checks mechanically that every quoted passage "
      f"occurs in the cited provision. Review kept all "
      f"{n_first - len(rejected)}, lowering three severities (`data/reading_review.json`).\n")

    for fam in FAM_ORDER:
        fr = [x for x in rows if x["family"] == fam]
        if not fr:
            continue
        w(f"## {FAM_TITLE[fam]}\n")
        for x in fr:
            w(f"### {x['citation']}: {x['kind']} ({x['severity']}, {x['basis']})\n")
            w(f"> {x['words']}\n")
            w(f"{x['explanation']}\n")
            if x.get("fix"):
                w(f"*Fix:* {x['fix']}\n")
            w(f"[Official text]({x['official_url']})" + (f" · Lean: `{x['lean_decl']}`" if x["lean_decl"] else "") + "\n")

    w("## Markup errors in the official XML\n")
    w("The words are right but the link behind them is wrong. These are publishing errors, not faults in the law.\n")
    for m in csv.DictReader((ROOT / "results/markup.csv").open()):
        w(f"- **{m['citation']}**: “{m['words']}”: {m['explanation']}")
    w("")

    w("## Reports rejected on second reading\n")
    w("Listed for transparency; none is counted.\n")
    for f, v in rejected:
        w(f"- **{f['citation']}** ({f['kind']}): {v['why']}")
    w("")

    w("## Compared with Lexifina's US results\n")
    w("Same pipeline shape and taxonomy, so counts are comparable in kind but not in scale: this corpus is "
      f"{sum(c['units_in_force'] for c in summ['corpus'].values()):,} units in force, a small fraction of the US Code. As in the US work, wording slips and stale names dominate and true "
      "logic faults are few, the reference layer is where proof does most of its work, and most first-reading "
      "reports that fail do so on a saving reading. Two things are specific to NZ: repealed provisions keep their "
      "numbers and reinserted ones can share a designation with them (ERA ss 95A to 95G), which the structure layer "
      "has to model; and the PCO XML carries links for most references, so link-versus-words disagreements are a "
      "check of their own.\n")

    w("## Caveats\n")
    w("- **Readings are model judgements.** Two independent readings and a review make false positives less likely, "
      "but there is no measured false-positive rate, and recall is unknown. A lawyer should check any fault before "
      "it is relied on or reported to PCO.\n"
      "- **Not checked against case law or legislative history.** A court may already read some of these as working.\n"
      "- **References to other enactments** (374) are parsed but not resolved; the title screen only checks whether a "
      "named Act is still in force.\n"
      "- **No rules layer.** The Lean model covers structure and references; the norms themselves are not formalised, "
      "so logic faults rest on reading, not proof.\n"
      "- **Versions.** Each instrument is the latest consolidation at the date shown; amendments not yet consolidated "
      "are not reflected.\n")
    (ROOT / "REPORT.md").write_text("\n".join(L))
    print(f"REPORT.md: {len(rows)} faults, {len(rejected)} rejected listed")


if __name__ == "__main__":
    main()
