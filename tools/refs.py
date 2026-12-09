"""Read every cross-reference from the words of the corpus and resolve it against the parsed structure.

Two sources of references:
* the words themselves ("section 103(1)(c) to (k)", "subsection (2)(b)", "clause 3 of Schedule 1AA",
  "section 237 of the Employment Relations Act 2000"), read by the grammar below; and
* the links PCO marks in the XML (`intref`, `extref`), whose target is an element id: each is resolved and its words
  compared with the designation of the element it points at.

Output: build/refs.jsonl (one reference per line) and build/links.jsonl.
Each reference: where it is (inst, uid, path), its words, what it names (inst, uid, path; a range gives two), how it
resolved: `ok`, `inactive` (exists, not in force), `missing-sub` (the unit exists, not the subdivision), `missing-unit`,
`missing-container` (Part, subpart, Schedule), `external` (an enactment outside the corpus), `unresolved` (the grammar
could not tell what is named), and `level` (the designation exists, at another level than the word says).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"

SUBLVL = {  # level words that name a subdivision of the current unit, and the depth they name
    "subsection": 1, "subclause": 1, "subregulation": 1, "subrule": 1,
    "paragraph": 2, "subparagraph": 3, "subsubparagraph": 4,
}
UNITW = {"section": "s", "regulation": "r", "clause": "c", "rule": "r"}
ACT = r"the\s+[A-Z][A-Za-z'’,\-\s()]*?(?:Act|Regulations|Rules|Order)(?:\s+\d{4})?"
DESIG = r"\d+[A-Z]*(?:\([0-9A-Za-z]{1,5}\))*"
SUBD = r"(?:\([0-9A-Za-z]{1,5}\))+"
CONJ = r"\s*(?:,\s*(?:and\s+|or\s+)?|\s+and/or\s+|\s+and\s+|\s+or\s+|\s+to\s+)\s*"
OFTAIL = (r"(?:\s+of\s+(?P<of>this Act|these regulations|this order|these rules|the Act|the principal Act|that Act|"
          r"those regulations|that order|this Schedule|"
          r"Schedule\s+\d+[A-Z]*(?:\s+of\s+(?:this Act|these regulations|the Act|"
          r"the\s+[A-Z][A-Za-z'’,\-\s()]*?(?:Act|Regulations|Rules|Order)(?:\s+\d{4})?))?|"
          r"Part\s+\d+[A-Z]*(?:\s+of\s+(?:this Act|the Act))?|"
          r"the\s+(?:\d{4}\s+(?:Act|amendment Act|Amendment Act))|"
          r"the\s+[A-Z][A-Za-z'’,\-\s()]*?(?:Act|Regulations|Rules|Order|Code)(?:\s+\d{4})?(?:\s+\(No\s+\d+\))?))?")

REF = re.compile(
    r"\b(?P<word>[Ss]ections?|[Rr]egulations?|[Cc]lauses?|[Rr]ules?)\s+(?P<list>" + DESIG + r"(?:" + CONJ + r"(?:" +
    DESIG + r"|" + SUBD + r"))*)" + OFTAIL)
SUBREF = re.compile(
    r"\b(?P<word>[Ss]ub(?:section|clause|regulation|rule|paragraph|subparagraph)s?|[Pp]aragraphs?)\s+(?P<list>" +
    SUBD + r"(?:" + CONJ + SUBD + r")*)(?:\s+of\s+(?P<uword>section|regulation|clause)\s+(?P<unum>" + DESIG + r")"
    r"(?:\s+of\s+(?P<uof>Schedule\s+\d+[A-Z]*|this Act|the Act|the\s+[A-Z][A-Za-z'’,\-\s()]*?(?:Act|Regulations)"
    r"(?:\s+\d{4})?))?)?(?:\s+of\s+(?:subsection|subclause)\s+\((?P<ofsub>\d+[A-Z]*)\))?(?P<anaphor>\s+of\s+(?:that|this|the)\s+(?:section|clause|regulation|definition|"
    r"subsection|subclause|paragraph|Act|order|form|notice))?" + OFTAIL)
SUBSHARED = re.compile(CONJ + r"(?:[Ss]ub)?(?:sections?|clauses?|paragraphs?|regulations?)\s+" + SUBD +
                       r"\s+of\s+(?!subsection|subclause)")
EXCEPT = re.compile(r"\b(?P<w>section|regulation|clause)\s+(?P<n>\d+[A-Z]*)\s*\((?:except|other than|excluding|but not)"
                    r"\s*$")
PARTREF = re.compile(r"\b(?P<word>Parts?|[Ss]ubparts?|Schedules?)\s+(?P<list>\d+[A-Z]*(?![.\dA-Z])(?:" + CONJ +
                     r"\d+[A-Z]*(?![.\dA-Z]))*)(?:\s+of\s+(?P<of>Part\s+\d+[A-Z]*(?:\s+of\s+(?:this Act|the Act|"
                     r"these regulations|that Act|" + ACT + r"))?|this Act|the Act|these regulations|that Act|" + ACT +
                     r"))?")
SHARED = re.compile(CONJ + r"(?:[Ss]ections?|[Rr]egulations?|[Cc]lauses?)\s+" + DESIG + r"(?:" + CONJ + DESIG + r")*" +
                    OFTAIL)
LEADIN = re.compile(r"(?:following|these|those|the)\s+(?:provisions|sections|clauses|regulations)\s+of\s+"
                    r"(?P<of>the\s+[A-Z][A-Za-z'’,\-\s()]*?(?:Act|Regulations|Rules|Order)(?:\s+\d{4})?)")


ACTNAME = re.compile(r"the\s+(?:[A-Z][a-z'’()]*\s+|and\s+|of\s+|for\s+|\(\w+\)\s+)*?[A-Z]?[a-z]*\s*"
                     r"(?:Act|Regulations|Rules|Order)\s+\d{4}")
LEADIN2 = re.compile(r"provisions of that (?:Act|order|regulations)")
AMENDS = re.compile(r"^(?:Consequential\s+)?[Aa]mendments?\s+to\s+(?P<t>.*?(?:Act|Regulations|Rules|Order)\s+\d{4})")


def context_of(before: str, parent: str, u: dict | None = None) -> str | None:
    """A list introduced by "the following provisions of the X Act" (or "of that Act", X named earlier), or a
    provision in a Part headed "Amendments to the X Act": the items name provisions of X."""
    for txt in (before, parent):
        ms = list(LEADIN.finditer(txt or ""))
        if ms:
            return ms[-1].group("of")
        if txt and LEADIN2.search(txt):
            names = ACTNAME.findall(txt[:LEADIN2.search(txt).start()])
            if names:
                return names[-1]
    for h in (u or {}).get("part_headings", []):
        am = AMENDS.match(h)
        if am:
            t = am.group("t")
            return t if t.lower().startswith("the ") else "the " + t
    return None


def shape(c: str) -> str:
    if re.fullmatch(r"\d+[A-Z]*", c):
        return "num"
    if re.fullmatch(r"[A-Z]+", c):
        return "upper"
    if re.fullmatch(r"[ivxl]+", c):
        return "roman?"
    return "lower"


def compatible(a: str, b: str) -> bool:
    return a == b or {a, b} == {"lower", "roman?"}


def continue_path(prev: list[str], sub: list[str], exists) -> list[str]:
    """The next item of a list ("(1)(b) and (c)", "(2)(b) and (c) and (3)"): its first designation takes the place of
    the deepest designation of the item before it at the same level, or goes below it. Where the shape does not settle
    the level (is "(i)" a paragraph or a subparagraph?), the structure does."""
    if not sub:
        return prev
    cands = []
    for j in range(len(prev) - 1, -1, -1):
        if prev[j].startswith("def["):
            continue
        if compatible(shape(prev[j]), shape(sub[0])):
            cands.append(prev[:j] + sub)
    cands.append(prev + sub)
    for c in cands:
        if exists(c):
            return c
    return cands[0]


def base_for(cur: list[str], levels: int) -> list[str]:
    """The first `levels` designations of `cur`, with the definitions among and right after them."""
    out, n = [], 0
    for c in cur:
        if c.startswith("def["):
            out.append(c)
            continue
        if n == levels:
            break
        out.append(c)
        n += 1
    if n < levels:
        return out
    return out


def parent_text(u: dict, path: str) -> str:
    if not path:
        return ""
    parts = path.split("/")
    texts = [u["text"]] + [u["S"][p]["text"] for p in ("/".join(parts[:i]) for i in range(1, len(parts)))
                           if p in u["S"]]
    return " ".join(texts)


AMENDING = re.compile(r"\b(amended|repealed|replaced|inserted|revoked|substituted|consequential amendments?)\b", re.I)
HISTORIC = re.compile(r"(as it was|before (it was|its|the) (amend|repeal|replace|revoc|commence)|despite its repeal|"
                      r"as in force|as enacted|as if .{0,40}had not been|repealed|revoked|immediately before|"
                      r"continues? to apply|as amended by|as inserted by|as replaced by)", re.I)


def load():
    corpus = json.loads((ROOT / "corpus.json").read_text())
    insts = {}
    for c in corpus:
        d = json.loads((BUILD / f"{c['key']}.json").read_text())
        d["U"] = {u["uid"]: u for u in d["units"]}
        d["C"] = {x["cid"]: x for x in d["containers"]}
        for u in d["units"]:
            u["S"] = {s["path"]: s for s in u["subs"]}
        insts[c["key"]] = d
    return corpus, insts


def mask_quotes(t: str) -> str:
    """Blank out words in quotation marks (amending text, defined phrases) keeping offsets."""
    return re.sub(r"“[^”]*”", lambda m: " " * len(m.group(0)), t)


def split_list(lst: str) -> list[tuple[str, str]]:
    """'4, 5, and 7 to 9' -> [('', '4'), (',', '5'), ('and', '7'), ('to', '9')]."""
    toks = re.split(r"(" + CONJ + r")", lst)
    out, conj = [], ""
    for t in toks:
        if not t:
            continue
        if re.fullmatch(CONJ, t):
            conj = "to" if re.search(r"\bto\b", t) else ","
        else:
            out.append((conj, t.strip()))
            conj = ""
    return out


def parse_desig(d: str) -> tuple[str, list[str]]:
    m = re.match(r"(\d+[A-Z]*)?((?:\([^)]+\))*)$", d)
    if not m:
        return d, []
    return m.group(1) or "", re.findall(r"\(([^)]+)\)", m.group(2) or "")


class Resolver:
    def __init__(self, corpus, insts):
        self.antecedent: str | None = None  # the Act "that Act" points back to, set per reference
        self.insts = insts
        self.by_title = {c["title"].lower(): c["key"] for c in corpus}

    def inst_of(self, cur: str, of: str | None) -> tuple[str | None, str]:
        """Which instrument a reference names, from its 'of ...' words. Returns (key or None, how)."""
        d = self.insts[cur]
        if not of or of.lower() in ("this act", "these regulations", "this order", "these rules", "this schedule"):
            return cur, "self"
        o = of.lower()
        if o.startswith("schedule") or o.startswith("part"):
            inner = re.match(r"(?:schedule|part)\s+\S+\s+of\s+(.*)$", of, re.I)
            return self.inst_of(cur, inner.group(1)) if inner else (cur, "self")
        if o in ("the act", "the principal act"):
            return (d["parent"] or (cur if d["kind"] == "act" else None)), "parent"
        if o in ("that act", "those regulations", "that order"):
            if self.antecedent:
                k, h = self.inst_of(cur, self.antecedent)
                return k, ("anaphor-" + h) if h != "external" else "external"
            return None, "anaphor"
        t = re.sub(r"^the\s+", "", o).strip()
        if t in self.by_title:
            return self.by_title[t], "title"
        return None, "external"

    def unit(self, key: str, uid: str):
        return self.insts[key]["U"].get(uid)

    @staticmethod
    def through_defs(u: dict, p: str) -> str | None:
        """The one subdivision whose path, read without its definition levels, is `p` ("4/d" for "4/def[x]/d")."""
        hits = [x["path"] for x in u["subs"]
                if "/".join(c for c in x["path"].split("/") if not c.startswith("def[")) == p]
        return hits[0] if len(hits) == 1 else None

    def exists(self, key: str, uid: str, path: list[str]) -> bool:
        u = self.unit(key, uid)
        p = "/".join(path)
        return u is not None and (p == "" or p in u["S"] or self.through_defs(u, p) is not None)

    def check(self, key: str, uid: str, path: list[str], want_depth: int | None = None):
        """Resolve one designation: unit `uid` of `key`, subdivision `path`."""
        u = self.unit(key, uid)
        if u is None:
            return {"status": "missing-unit"}
        p = "/".join(path)
        if u["status"] != "inForce":
            return {"status": "inactive", "unit_status": u["status"]}
        if p == "":
            return {"status": "ok"}
        s = u["S"].get(p)
        if s is None and self.through_defs(u, p):
            s = u["S"][self.through_defs(u, p)]
        if s is None:
            # does the last designation exist at another level of this unit?
            alts = [x["path"] for x in u["subs"] if x["label"] == path[-1]]
            if alts:
                return {"status": "level", "alts": alts}
            return {"status": "missing-sub"}
        if u["status"] != "inForce" or s["status"] != "inForce":
            return {"status": "inactive", "unit_status": u["status"], "sub_status": s["status"]}
        return {"status": "ok"}


def unit_uid(word: str, num: str, cur_unit: dict, of: str | None, target_kind: str) -> str:
    w = word.lower().rstrip("s")
    if w == "clause":
        sch = None
        if of:
            m = re.match(r"Schedule\s+(\d+[A-Z]*)", of)
            if m:
                sch = m.group(1)
        if sch is None:
            sch = cur_unit.get("schedule")
        return f"sch{sch}/c{num}" if sch else f"?c{num}"
    if w == "section":
        return f"s{num}"
    return f"r{num}"


def extract(res: Resolver, key: str, u: dict, path: str, text: str, out: list[dict]) -> None:
    d = res.insts[key]
    t = mask_quotes(text)
    cur_path = path.split("/") if path else []

    def emit(m, kind, name, tinst, tuid, tpath, r, extra=None):
        rec = {"inst": key, "uid": u["uid"], "path": path, "words": m.group(0).strip(), "kind": kind,
               "amending": bool(AMENDING.search(u.get("heading", ""))),
               "title_unit": u.get("heading", "") == "Title",
               "name": name, "t_inst": tinst, "t_uid": tuid, "t_path": "/".join(tpath),
               "historic": bool(HISTORIC.search(t[max(0, m.start() - 160): m.end() + 160])),
               **r}
        if extra:
            rec.update(extra)
        out.append(rec)

    def antecedent(pos: int) -> str | None:
        names = ACTNAME.findall(t[:pos]) or ACTNAME.findall(parent_text(u, path))
        names = [n for n in names if not re.match(r"the\s+\d{4}\s", n)]
        return names[-1] if names else None

    for m in REF.finditer(t):
        res.antecedent = antecedent(m.start())
        word, of = m.group("word"), m.group("of")
        w = word.lower().rstrip("s")
        if word[0].isupper() and w in ("rule", "regulation") and re.fullmatch(r"\d{4}", m.group("list")):
            continue  # "High Court Rules 2016": a title, not a designation
        how_ctx = None
        if not of:
            sh = SHARED.match(t, m.end())
            if sh and sh.group("of"):
                of, how_ctx = sh.group("of"), "shared"
        if not of:
            lead = context_of(t[:m.start()], parent_text(u, path), u)
            if lead:
                of, how_ctx = lead, "lead-in"
        if w in ("regulation", "rule") and d["kind"] == "act" and not of:
            continue  # "regulation 5" in an Act: regulations under it, not a unit of it
        if w == "clause" and not of and not u.get("schedule"):
            continue  # a clause of an agreement or of a Bill, not a unit of this instrument
        tinst, how = res.inst_of(key, of)
        if how_ctx and how not in ("self", "external"):
            how = how_ctx
        if w == "section" and d["kind"] == "regulation" and how == "self":
            tinst, how = d["parent"], "parent-implied"
        if w == "regulation" and d["kind"] == "act" and how == "self":
            continue
        items = split_list(m.group("list"))
        prev_num, prev_sub = None, []
        for conj, des in items:
            num, sub = parse_desig(des)
            if num == "" and prev_num:  # "section 41(3) or (4)": a subdivision of the last section named
                num = prev_num
                if tinst is not None:
                    uid0 = unit_uid(word, num, u, of, w)
                    sub = continue_path(prev_sub, sub, lambda p: res.exists(tinst, uid0, p))
            if tinst is None:
                emit(m, "unit", des, None, None, sub, {"status": "external" if how == "external" else "unresolved",
                                                        "of": of})
            else:
                uid = unit_uid(word, num, u, of, w)
                r = res.check(tinst, uid, sub) if not uid.startswith("?") else {"status": "unresolved"}
                emit(m, "unit", des, tinst, uid, sub, r, {"of": of, "how": how, "range_end": conj == "to"})
            prev_num, prev_sub = num, sub

    for m in SUBREF.finditer(t):
        res.antecedent = antecedent(m.start())
        word, of = m.group("word").lower().rstrip("s"), m.group("of")
        if u["kind"] == "schedule":
            continue  # a form or table: its paragraphs are its own, not subdivisions of law
        if of or m.group("anaphor") or SUBSHARED.match(t, m.end()):
            # "paragraph (a) of this Act", "subsection (2) of that section", "paragraph (a) or paragraph (b) of
            # section 73(1)": the place is named by words the grammar does not follow
            emit(m, "sub", m.group("list"), None, None, [], {"status": "unresolved"})
            continue
        depth = SUBLVL.get(word, 1)
        ex = EXCEPT.search(t[max(0, m.start() - 80):m.start()])
        if ex and not m.group("unum"):
            # "section 26 (other than subsection (2)(i))": a subdivision of the unit just named
            after = re.match(r"\)\s+of\s+(?P<of>" + ACT + r")", t[m.end():m.end() + 120])
            tinst, how = res.inst_of(key, after.group("of") if after else None)
            uid = unit_uid(ex.group("w"), ex.group("n"), u, None, ex.group("w"))
            prev = []
            for conj, des in split_list(m.group("list")):
                _, sub = parse_desig(des)
                if prev and tinst is not None:
                    sub = continue_path(prev, sub, lambda p: res.exists(tinst, uid, p))
                if tinst is None:
                    emit(m, "sub", des, None, None, sub, {"status": "external" if how == "external" else "unresolved"})
                else:
                    emit(m, "sub", des, tinst, uid, sub, res.check(tinst, uid, sub),
                         {"level_word": word, "how": "parenthetical"})
                prev = sub
            continue
        if m.group("unum"):  # "subsection (2) of section 5": a subdivision of another unit
            uof = m.group("uof")
            tinst, how = res.inst_of(key, uof if uof and not uof.startswith("Schedule") else None)
            if m.group("uword") == "section" and d["kind"] == "regulation" and how == "self":
                tinst, how = d["parent"], "parent-implied"
            unum, upath = parse_desig(m.group("unum"))
            uid = unit_uid(m.group("uword"), unum, u, uof, m.group("uword"))
            prev = []
            for conj, des in split_list(m.group("list")):
                _, sub = parse_desig(des)
                sub = upath + sub
                if prev and tinst is not None:
                    sub = continue_path(prev, sub[len(upath):], lambda p: res.exists(tinst, uid, p))
                if tinst is None:
                    emit(m, "sub", des, None, None, sub, {"status": "external" if how == "external" else "unresolved"})
                    continue
                emit(m, "sub", des, tinst, uid, sub, res.check(tinst, uid, sub), {"level_word": word, "how": how})
                prev = sub
            continue
        # the base: the path of the current subdivision above the level the word names
        # (a definition, "def[...]", is not a level: it stays in the base of what sits below it)
        if m.group("ofsub"):
            base = [m.group("ofsub")]
            depth = 2
        else:
            base = base_for(cur_path, depth - 1)
            # a unit with no numbered subsections: its paragraphs sit at depth 1
            if depth >= 2 and not any(re.fullmatch(r"\d+[A-Z]*", x["path"].split("/")[0]) for x in u["subs"]):
                base = base_for(cur_path, depth - 2)
        prev = []
        for conj, des in split_list(m.group("list")):
            _, sub = parse_desig(des)
            if prev:
                target = continue_path(prev, sub, lambda p: res.exists(key, u["uid"], p))
            else:
                target = base + sub
                if not res.exists(key, u["uid"], target) and depth >= 2:
                    # NZ drafting may name a paragraph of another subsection without the subsection
                    if res.exists(key, u["uid"], sub):
                        target = sub
            r = res.check(key, u["uid"], target)
            emit(m, "sub", des, key, u["uid"], target, r, {"level_word": word, "range_end": conj == "to"})
            prev = target

    for m in PARTREF.finditer(t):
        res.antecedent = antecedent(m.start())
        word, of = m.group("word").lower().rstrip("s"), m.group("of")
        act_of = re.sub(r"^Part\s+\d+[A-Z]*\s+of\s+", "", of) if of else None
        if act_of and act_of.startswith("Part"):
            act_of = None
        if not act_of:
            sh = re.match(r"(?:\s+(?:and|or)\s+|,\s*)(?:sections?|subparts?|Parts?|clauses?)\s+[^;:—]*?\s+of\s+(?P<of>"
                          r"that Act|" + ACT + r")", t[m.end():m.end() + 160])
            if sh:
                act_of = sh.group("of")
        if not act_of and re.match(r"\s+of\s+(?!this\b|the\b|that\b|these\b)[A-Z]", t[m.end():m.end() + 30]):
            emit(m, "container", m.group("list"), None, None, [], {"status": "external"})
            continue
        if not act_of and word in ("part", "subpart", "schedule"):
            act_of = context_of(t[:m.start()], parent_text(u, path), u)
        tinst, how = res.inst_of(key, act_of) if act_of else (key, "self")
        if tinst == key and d["kind"] == "regulation" and word == "schedule" and how == "self":
            pass
        if tinst is None:
            emit(m, "container", m.group("list"), None, None, [], {"status": "external" if how == "external"
                                                                    else "unresolved", "of": of})
            continue
        for conj, des in split_list(m.group("list")):
            bare_subpart = False
            if word == "subpart":
                pm = re.match(r"Part\s+(\d+[A-Z]*)", of or "")
                bare_subpart = pm is None
                part = pm.group(1) if pm else next((p[2:] for p in u["parts"] if p.startswith("pt")), None)
                cid = f"pt{part}/spt{des}"
            else:
                cid = {"part": "pt", "schedule": "sch"}[word] + des
            c = res.insts[tinst]["C"].get(cid)
            if c is None and word == "schedule" and how == "self" and d["parent"]:
                # an order or regulations naming a schedule it does not have: the Act's schedule
                pc = res.insts[d["parent"]]["C"].get(cid)
                if pc is not None:
                    tinst, c, how = d["parent"], pc, "parent-implied"
            if c is None and bare_subpart:
                r = {"status": "unresolved"}
            elif c is None:
                r = {"status": "missing-container"}
            else:
                r = {"status": "ok" if c["status"] == "inForce" else "inactive"}
            emit(m, "container", des, tinst, cid, [], r, {"range_end": conj == "to", "how": how})


LINKW = re.compile(r"^(?:(?P<w>sections?|ss?|regulations?|rr?|clauses?|cls?|rules?|Parts?|pts?|subparts?|"
                   r"Schedules?|schs?|forms?|items?)\s+)?(?P<n>\d+[A-Z]*|(?-i:[A-Z]{1,2})\b)?(?P<sub>(?:\([^)]+\))*)", re.I)


def link_agrees(inst: dict, tgt: dict, words: str) -> dict:
    """Whether a link's words name the element its href points at: the number in the words is the target's number,
    and any subdivisions the words add exist in it. A target below the unit (a subsection with an id) is compared
    on its unit's number and the full path."""
    m = LINKW.match(words.strip())
    if not m or not (m.group("n") or m.group("sub")):
        return {"agree": None}
    num, subs = m.group("n"), re.findall(r"\(([^)]+)\)", m.group("sub") or "")
    uid = tgt["uid"]
    unit = inst["U"].get(uid)
    if unit is None:  # a container: Part, subpart, Schedule, schedule part, form
        c = inst["C"].get(uid)
        lab = (c or {}).get("label", "")
        lab = re.sub(r"^(Part|Form|Schedule)\s+", "", lab, flags=re.I)
        if num is None or c is None or c["tag"] == "form":
            return {"agree": None}
        return {"agree": num == lab, "said": num, "is": lab}
    if num is None:  # "(2)" alone: a subdivision of the unit linked
        p = "/".join(subs)
        return {"agree": p in unit["S"] or tgt["path"].endswith(p), "said": words, "is": tgt["path"]}
    if num != unit["label"]:
        return {"agree": False, "said": num, "is": unit["label"]}
    p = "/".join(subs)
    if p and not (p in unit["S"] or Resolver.through_defs(unit, p)):
        return {"agree": False, "said": words, "is": f"{unit['label']} has no ({')('.join(subs)})"}
    return {"agree": True}


def main() -> None:
    corpus, insts = load()
    res = Resolver(corpus, insts)
    out: list[dict] = []
    for key, d in insts.items():
        for u in d["units"]:
            if u["status"] != "inForce":
                continue  # words of a repealed provision are not law
            extract(res, key, u, "", u["text"], out)
            for s in u["subs"]:
                if s["status"] == "inForce":
                    extract(res, key, u, s["path"], s["text"], out)
    # links: resolve the href, compare the link's designation with the element it points at
    links = []
    idx = {k: d["idmap"] for k, d in insts.items()}
    for key, d in insts.items():
        for ln in d["links"]:
            href = ln["href"]
            hit = [(k, idx[k][href]) for k in idx if href in idx[k]]
            rec = dict(ln, inst=key)
            if not hit:
                rec["status"] = "external" if ln["tag"] == "extref" else "dangling-link"
            else:
                k, tgt = hit[0]
                rec.update(t_inst=k, t_uid=tgt["uid"], t_path=tgt["path"], t_tag=tgt["tag"], t_label=tgt["label"])
                if ln["tag"] == "intref" and k != key:
                    rec["status"] = "intref-to-other"
                else:
                    rec["status"] = "resolved"
                rec.update(link_agrees(insts[k], tgt, ln["words"]))
            links.append(rec)
    with open(BUILD / "refs.jsonl", "w") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(BUILD / "links.jsonl", "w") as f:
        for r in links:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    from collections import Counter
    print("refs", len(out), Counter(r["status"] for r in out).most_common(), file=sys.stderr)
    print("links", len(links), Counter(r["status"] for r in links).most_common(), file=sys.stderr)


if __name__ == "__main__":
    main()
