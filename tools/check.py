"""Mechanical checks over the parsed structure, the resolved references and the PCO links.

Every hit is a candidate, not a fault: each is judged on a reading of the words (data/triage.jsonl) before it is
reported, because a misread structure or a misparsed citation can mislead a check.

Checks:
* ref-missing      a reference names a unit or subdivision that does not exist (status missing-unit / missing-sub /
                   missing-container), or exists only at another level than its level word says (status level)
* ref-inactive     a reference names a repealed or revoked provision, with no words nearby that mark it as historical
                   ("as it was before", "despite its repeal", ...) and not in a provision that itself amends
* link-dangling    a PCO intref whose target id is not in the instrument
* link-mismatch    a PCO link whose words name another provision than the element it points at
* duplicate        two in-force siblings carry one designation
* gap              a designation is skipped in a run of siblings (repealed provisions keep their numbers in NZ
                   reprints, so a skipped number is not explained by a repeal)
* parens           a subdivision's words open a parenthesis they never close, or close one never opened
* def-overlap      one term defined twice in one instrument where the two scopes can both apply

Output: build/candidates.jsonl, one per line, each with a stable `cid`.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
ROMAN = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv", "xvi",
         "xvii", "xviii", "xix", "xx"]


def cid_of(*parts: str) -> str:
    return hashlib.sha1("|".join(parts).encode()).hexdigest()[:12]


def load():
    corpus = json.loads((ROOT / "corpus.json").read_text())
    return corpus, {c["key"]: json.loads((BUILD / f"{c['key']}.json").read_text()) for c in corpus}


def cite(inst: dict, uid: str, path: str = "") -> str:
    """A citation as a person writes it: 'ERA s 67B(2)(a)', 'ERA sch 1AA cl 2(4)'."""
    abbrev = inst["key"].upper()
    m = re.match(r"sch([^/]*)/(?:pt([^/]+)/)?c(.+)$", uid)
    if m:
        head = f"sch {m.group(1)}" + (f" pt {m.group(2)}" if m.group(2) else "") + f" cl {m.group(3)}"
    elif uid.startswith("sch"):
        head = f"sch {uid[3:]}"
    elif uid == "front":
        head = "making statement"
    elif re.fullmatch(r"(?:(?:pt|spt|sbpt)[^/]+/?)+", uid):
        names = {"pt": "pt", "spt": "subpt", "sbpt": "subpt"}
        head = " ".join(f"{names[p]} {lab}" for p, lab in re.findall(r"(sbpt|spt|pt)([^/]+)", uid))
    else:
        head = f"{uid[0]} {uid[1:]}"
    tail = ""
    for c in path.split("/") if path else []:
        tail += f", definition of “{c[4:-1]}”" if c.startswith("def[") else f"({c})"
    return f"{abbrev} {head}{tail}"


def seq_class(labels: list[str]) -> str | None:
    if not labels:
        return None
    f = labels[0]
    if re.fullmatch(r"\d+", f):
        return "num"
    if f == "i" and (len(labels) == 1 or labels[1] in ("ii", "ia")):
        return "roman"
    if re.fullmatch(r"[a-z]", f):
        return "letter"
    if re.fullmatch(r"[A-Z]", f):
        return "upper"
    return None


def primary(label: str, cls: str) -> int | None:
    """The position of a label in its run, for labels that are not insertions ("4A", "ab", "ia" are)."""
    if cls == "num":
        return int(label) if re.fullmatch(r"\d+", label) else None
    if cls == "roman":
        return ROMAN.index(label) + 1 if label in ROMAN else None
    if cls == "letter":
        return ord(label) - 96 if re.fullmatch(r"[a-z]", label) else None
    if cls == "upper":
        return ord(label) - 64 if re.fullmatch(r"[A-Z]", label) else None
    return None


def label_at(n: int, cls: str) -> str:
    return {"num": str(n), "roman": ROMAN[n - 1] if n <= len(ROMAN) else "?", "letter": chr(96 + n),
            "upper": chr(64 + n)}[cls]


def run_gaps(labels: list[str]) -> list[tuple[str, str, str]]:
    """(before, skipped, after) for each primary designation skipped in a run of sibling labels."""
    cls = seq_class(labels)
    if cls is None:
        return []
    out = []
    prims = [(lab, primary(lab, cls)) for lab in labels]
    prims = [(lab, p) for lab, p in prims if p is not None]
    for (a, pa), (b, pb) in zip(prims, prims[1:]):
        if pb > pa + 1 and pb - pa <= 3:
            for k in range(pa + 1, pb):
                out.append((a, label_at(k, cls), b))
    return out


def parens_unbalanced(t: str) -> bool:
    t = re.sub(r"“[^”]*”", "", t)
    d = 0
    for ch in t:
        if ch == "(":
            d += 1
        elif ch == ")":
            if d == 0:
                return True
            d -= 1
    return d != 0


def scope_of(text: str) -> str:
    m = re.match(r"\s*In\s+(?:this|these)\s+(Act|section|subsection|Part|subpart|Schedule|clause|subclause|"
                 r"regulations?|regulation|order|rules)\b", text)
    return m.group(1).lower() if m else "?"


def main() -> None:
    corpus, insts = load()
    out: list[dict] = []

    def add(check: str, inst: str, uid: str, path: str, words: str, why: str, **kw) -> None:
        c = {"cid": cid_of(check, inst, uid, path, words, kw.get("target", "")), "check": check, "inst": inst,
             "uid": uid, "path": path, "citation": cite(insts[inst], uid, path), "words": words, "why": why, **kw}
        out.append(c)

    # references read from the words
    for line in open(BUILD / "refs.jsonl"):
        r = json.loads(line)
        st = r["status"]
        if r.get("amending") or r.get("title_unit"):
            continue  # words of an amending provision name places in the enactment it amends, as it then stood
        if st in ("missing-unit", "missing-sub", "missing-container", "level"):
            tgt = cite(insts[r["t_inst"]], r["t_uid"], r["t_path"]) if r.get("t_inst") else ""
            why = {"missing-unit": "names a provision the instrument does not have",
                   "missing-sub": "names a subdivision the provision does not have",
                   "missing-container": "names a Part, subpart or Schedule that does not exist",
                   "level": f"no such subdivision at that level; the designation exists at {r.get('alts')}"}[st]
            add("ref-missing", r["inst"], r["uid"], r["path"], r["words"], why, target=tgt, status=st,
                historic=r["historic"], amending=r.get("amending", False), alts=r.get("alts"),
                t_inst=r.get("t_inst"), t_uid=r.get("t_uid"), t_path=r.get("t_path"))
        elif st == "inactive":
            tgt = cite(insts[r["t_inst"]], r["t_uid"], r["t_path"])
            add("ref-inactive", r["inst"], r["uid"], r["path"], r["words"],
                "names a provision that is repealed or revoked", target=tgt, historic=r["historic"],
                status=st, t_inst=r["t_inst"], t_uid=r["t_uid"], t_path=r["t_path"])

    # PCO links
    for line in open(BUILD / "links.jsonl"):
        ln = json.loads(line)
        if ln["uid"] is None:
            continue
        if ln["status"] == "dangling-link":
            add("link-dangling", ln["inst"], ln["uid"], ln["path"] or "", ln["words"],
                f"intref to id {ln['href']}, which is not in the instrument", href=ln["href"])
        elif ln.get("agree") is False:
            tgt = cite(insts[ln["t_inst"]], ln["t_uid"], ln["t_path"])
            superseded = "@" in ln["t_uid"]
            add("link-mismatch", ln["inst"], ln["uid"], ln["path"] or "", ln["words"],
                ("links to the repealed provision that earlier had this number" if superseded else
                 f"the words name {ln.get('said')} but the link points at {tgt}"),
                target=tgt, href=ln["href"], superseded=superseded)

    # numbering
    for key, d in insts.items():
        groups: dict[tuple, list] = defaultdict(list)
        for u in d["units"]:
            if u.get("superseded_number") or u["kind"] in ("schedule", "front"):
                continue
            body = u["uid"].rsplit("/", 1)[0] if "/" in u["uid"] else "body"
            groups[(key, "units", body)].append((u["label"], u["status"], u["uid"]))
            sib: dict[str, list] = defaultdict(list)
            for s in u["subs"]:
                if s["path"].split("/")[-1].startswith("def["):
                    continue
                parent = s["path"].rsplit("/", 1)[0] if "/" in s["path"] else ""
                sib[parent].append((s["label"], s["status"], s["path"]))
            for parent, labs in sib.items():
                groups[(key, u["uid"], parent)].append(labs)
        for (k, uid, parent), items in groups.items():
            runs = [items] if uid == "units" else items
            for labs in runs:
                live = [x for x in labs if x[1] == "inForce"]
                seen: dict[str, int] = defaultdict(int)
                for lab, _, p in live:
                    seen[lab] += 1
                for lab, n in seen.items():
                    if n > 1 and lab:
                        if uid == "units":
                            add("duplicate", k, f"{parent}/{lab}" if parent != "body" else lab, "", lab,
                                f"{n} in-force provisions numbered {lab}")
                        else:
                            add("duplicate", k, uid, (parent + "/" if parent else "") + lab, lab,
                                f"{n} in-force subdivisions designated ({lab})")
                labels = [x[0] for x in labs if x[0]]
                for before, skipped, after in run_gaps(labels):
                    if uid == "units":
                        add("gap", k, parent, "", f"{before} … {after}",
                            f"no provision numbered {skipped} between {before} and {after}", skipped=skipped,
                            before=before, after=after)
                    else:
                        add("gap", k, uid, parent, f"({before}) … ({after})",
                            f"no ({skipped}) between ({before}) and ({after})", skipped=skipped, before=before,
                            after=after)

    # parentheses, definitions
    for key, d in insts.items():
        for u in d["units"]:
            if u["status"] != "inForce" or u["kind"] == "schedule":
                continue
            for p, t, st in [("", u["text"], "inForce")] + [(s["path"], s["text"], s["status"]) for s in u["subs"]]:
                if st == "inForce" and t and parens_unbalanced(t):
                    add("parens", key, u["uid"], p, t[:300], "parentheses do not balance")
        by_term: dict[str, list] = defaultdict(list)
        units = {u["uid"]: u for u in d["units"]}
        for df in d["defs"]:
            u = units.get(df["uid"])
            if not u or u["status"] != "inForce" or not df["terms"]:
                continue
            parent = df["path"].rsplit("/", 1)[0] if "/" in df["path"] else ""
            lead = u["text"] if parent == "" else next((s["text"] for s in u["subs"] if s["path"] == parent), "")
            by_term[df["terms"][0].lower()].append((df, scope_of(lead)))
        for term, ds in by_term.items():
            wide = [x for x in ds if x[1] in ("act", "regulations", "regulation", "order", "rules")]
            if len(ds) > 1 and wide:
                for df, sc in ds:
                    if df is wide[0][0]:
                        continue
                    other = wide[0][0]
                    add("def-overlap", key, df["uid"], df["path"], df["text"][:300],
                        f"“{term}” is also defined for the whole instrument at "
                        f"{cite(d, other['uid'], other['path'])} (this definition's scope: {sc})",
                        target=cite(d, other["uid"], other["path"]), scope=sc)

    # keep one candidate per id
    uniq = {c["cid"]: c for c in out}
    with open(BUILD / "candidates.jsonl", "w") as f:
        for c in uniq.values():
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    from collections import Counter
    print(len(uniq), Counter(c["check"] for c in uniq.values()).most_common(), file=sys.stderr)


if __name__ == "__main__":
    main()
