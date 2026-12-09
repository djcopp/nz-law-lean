"""Parse the official PCO XML of each instrument into one JSON structure (build/<key>.json).

A unit is a section of an Act, a regulation (or clause of an order), a clause of a schedule, or a schedule with no
clauses. Each unit lists its subdivisions as paths ("2/a/i" is (2)(a)(i); "" is the unit's own words) with the status
the official text gives them (`deletion-status`, inherited from any enclosing element).

What is left out, and why:
* notes, history and the endnotes (`end`, which carries the "skeleton" text of amendment Acts): not the law's words;
* `amend` and `schedule.amendments`: words quoted for insertion in another enactment, whose references point into
  that enactment, not this one;
* the structure inside `form`: a form's numbered boxes are not subdivisions of law (its words are kept for reading).

Usage: python tools/parse.py            (all of corpus.json)
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {"notes", "history", "history-note", "end", "amend", "schedule.amendments", "cover", "front", "contents",
        "toc", "editorial-note", "cf", "empowering-prov", "label", "heading", "signature-block", "authorisation",
        "schedule.amendments.group2", "subprov.crosshead"}
BLOCK = {"para", "text", "def-para", "entry", "row", "item", "list"}
INVISIBLE = dict.fromkeys(map(ord, "﻿​‌‍⁠­"), None)

# Regulations take their sections from the Act they are made under ("the Act").
PARENT = {"ecr": "era", "erar": "era", "erpm": "era", "erin": "era", "ercg": "era", "er6a": "era",
          "mwo": "mwa", "pler": "plepa", "siwr": "siwa"}


def clean(s: str | None) -> str:
    return " ".join((s or "").translate(INVISIBLE).split())


def norm_label(s: str | None) -> str:
    s = clean(s).strip()
    s = s.strip(".")
    if s.startswith("(") and s.endswith(")") and s.count("(") == 1:
        s = s[1:-1]
    return s


def label_of(e: ET.Element) -> str:
    """An element's own label, with any words inserted into it by amendment (<label><insertwords>j</insertwords>)."""
    lab = e.find("label")
    return norm_label("".join(lab.itertext())) if lab is not None else ""


def words(e: ET.Element, stop=("label-para", "subprov", "prov")) -> str:
    """The element's own words: its text and inline children, not the subdivisions nested in it."""
    out: list[str] = []

    def walk(x: ET.Element, top: bool) -> None:
        if not top and (x.tag in stop or x.tag in SKIP):
            if x.tail:
                out.append(x.tail)
            return
        if x.tag in ("amend",):
            out.append(" “" + clean("".join(x.itertext())) + "” ")
            if x.tail and not top:
                out.append(x.tail)
            return
        block = x.tag in BLOCK
        if block:
            out.append(" ")
        if x.text:
            out.append(x.text)
        for c in x:
            walk(c, False)
        if block:
            out.append(" ")
        if x.tail and not top:
            out.append(x.tail)

    walk(e, True)
    return clean("".join(out))


class Parser:
    def __init__(self, key: str, path: Path):
        self.key = key
        self.root = ET.parse(path).getroot()
        self.parent = {c: p for p in self.root.iter() for c in p}
        self.units: list[dict] = []
        self.containers: list[dict] = []  # parts, subparts, schedules
        self.idmap: dict[str, dict] = {}   # xml id -> {uid, path, tag, label}
        self.defs: list[dict] = []
        self.links: list[dict] = []        # intref / extref, with the words of the link
        self.empowering: list[dict] = []
        self.editorial: list[dict] = []

    # ------------------------------------------------------------------ structure
    def status_of(self, e: ET.Element) -> str:
        x: ET.Element | None = e
        while x is not None:
            st = x.get("deletion-status")
            if st:
                return st  # repealed | revoked | expired
            x = self.parent.get(x)
        return "inForce"

    def inside(self, e: ET.Element, tags: set[str]) -> bool:
        x = self.parent.get(e)
        while x is not None:
            if x.tag in tags:
                return True
            x = self.parent.get(x)
        return False

    def schedule_of(self, e: ET.Element) -> str | None:
        x = self.parent.get(e)
        while x is not None:
            if x.tag == "schedule":
                return label_of(x)
            x = self.parent.get(x)
        return None

    def part_headings(self, e: ET.Element) -> list[str]:
        out = []
        x = self.parent.get(e)
        while x is not None:
            if x.tag in ("part", "subpart", "crosshead"):
                out.append(clean(x.findtext("heading")))
            x = self.parent.get(x)
        # crossheads are siblings, not ancestors: the nearest one before the provision
        prev = None
        par = self.parent.get(e)
        if par is not None:
            for c in par:
                if c is e:
                    break
                if c.tag == "crosshead":
                    prev = clean("".join(c.itertext()))
        if prev:
            out.append(prev)
        return list(reversed(out))

    def schedule_part(self, e: ET.Element) -> str | None:
        """A schedule divided by `head1` ("Part A") restarts its clause numbers in each part."""
        x = self.parent.get(e)
        while x is not None and x.tag != "schedule":
            if x.tag == "head1":
                return re.sub(r"^Part\s+", "", label_of(x))
            x = self.parent.get(x)
        return None

    def parts_of(self, e: ET.Element) -> list[str]:
        out = []
        x = self.parent.get(e)
        while x is not None:
            if x.tag in ("part", "subpart"):
                out.append(("pt" if x.tag == "part" else "spt") + label_of(x))
            x = self.parent.get(x)
        return list(reversed(out))

    def run(self) -> dict:
        r = self.root
        kind = r.tag  # act | regulation
        title = clean(r.findtext("cover/title"))
        for e in r.iter():
            if e.tag in ("part", "subpart", "schedule") and not self.inside(e, {"end", "amend", "schedule.amendments"}):
                lab = label_of(e)
                sch = self.schedule_of(e) if e.tag != "schedule" else None
                pre = {"part": "pt", "subpart": "spt", "schedule": "sch"}[e.tag]
                cid = (f"sch{sch}/" if sch else "") + "/".join(
                    [p for p in self.parts_of(e) if e.tag == "subpart"] + [pre + lab])
                c = {"cid": cid, "tag": e.tag, "label": lab, "heading": clean(e.findtext("heading")),
                     "status": self.status_of(e), "xml_id": e.get("id"), "schedule": sch}
                self.containers.append(c)
                if e.get("id"):
                    self.idmap[e.get("id")] = {"uid": cid, "path": "", "tag": e.tag, "label": lab}
        # schedule parts (head1) and forms are places a link may name
        for e in r.iter():
            if e.tag in ("head1", "form") and e.get("id") and not self.inside(e, {"end", "amend"}):
                sch = self.schedule_of(e)
                lab = label_of(e) if e.tag == "head1" else clean(e.findtext("form.heading") or e.findtext("heading") or "")
                cid = f"sch{sch}/" + (f"pt{re.sub(r'^Part\\s+', '', lab)}" if e.tag == "head1" else f"form@{e.get('id')}")
                self.containers.append({"cid": cid, "tag": e.tag, "label": lab, "heading": clean(e.findtext("heading")),
                                        "status": self.status_of(e), "xml_id": e.get("id"), "schedule": sch})
                self.idmap[e.get("id")] = {"uid": cid, "path": "", "tag": e.tag, "label": lab}
        front = r.find("front")
        if kind == "regulation" and front is not None:
            # the making statement: the provisions of the Acts the instrument is made under
            u = {"uid": "front", "kind": "front", "label": "", "heading": "Making statement", "status": "inForce",
                 "xml_id": front.get("id"), "schedule": None, "parts": [], "subs": [],
                 "text": clean(" ".join(clean("".join(t.itertext())) for t in front.iter("text")))}
            self._paths[id(front)] = ("front", "")
            self.units.append(u)
        for e in r.iter("prov"):
            if self.inside(e, {"end", "amend", "schedule.amendments", "form"}):
                continue
            self.unit(e, kind)
        # schedules with no clauses of their own: the schedule is the unit
        for e in r.iter("schedule"):
            if self.inside(e, {"end", "amend", "schedule.amendments"}):
                continue
            if any(True for p in e.iter("prov") if not self.inside(p, {"form", "amend"})):
                continue
            lab = label_of(e)
            uid = f"sch{lab}"
            u = {"uid": uid, "kind": "schedule", "label": lab, "heading": clean(e.findtext("heading")),
                 "form": any(True for _ in e.iter("form")),
                 "status": self.status_of(e), "xml_id": e.get("id"), "schedule": lab, "parts": [],
                 "subs": [], "text": clean(" ".join(clean("".join(t.itertext())) for t in e.iter("text")
                                                      if not self.inside(t, {"notes", "history", "end"})))}
            self.units.append(u)
        for e in r.iter():
            if e.tag in ("intref", "extref") and not self.inside(e, {"end", "history", "notes"}):
                self.link(e)
            if e.tag == "editorial-note":
                t = clean("".join(e.itertext()))
                if "Legislation Act 2019 requirements" not in t:
                    self.editorial.append({"at": self.where(e), "text": t})
        self.dedupe()
        return {"key": self.key, "kind": kind, "title": title,
                "as_at": r.get("date.as.at"), "parent": PARENT.get(self.key),
                "units": self.units, "containers": self.containers, "idmap": self.idmap,
                "defs": self.defs, "links": self.links, "empowering": self.empowering,
                "editorial": self.editorial}

    def dedupe(self) -> None:
        """The official text keeps a repealed provision beside a later one given its number (ERA ss 95A-95G: repealed in
        2018, new provisions under the same numbers in 2025). The number names the one in force; the others keep the
        number with their element id appended, so the structure still holds them."""
        by: dict[str, list[dict]] = {}
        for u in self.units:
            by.setdefault(u["uid"], []).append(u)
        for uid, us in by.items():
            if len(us) < 2:
                continue
            live = [u for u in us if u["status"] == "inForce"]
            keep = live[0] if live else us[-1]
            for u in us:
                if u is not keep:
                    u["uid"] = f"{uid}@{u['xml_id']}"
                    u["superseded_number"] = True
        # the same within a unit: a repealed subdivision beside a later one with its designation (ERA s 100(4), (5))
        for u in self.units:
            seen: dict[str, list[dict]] = {}
            for s_ in u["subs"]:
                seen.setdefault(s_["path"], []).append(s_)
            renamed: dict[str, str] = {}
            for p, ss in seen.items():
                if len(ss) < 2:
                    continue
                live = [x for x in ss if x["status"] == "inForce"]
                keep = live[0] if live else ss[0]
                k = 0
                for x in ss:
                    if x is not keep:
                        k += 1
                        renamed[id(x)] = f"{p}@{k}"
            if renamed:
                # a renamed subdivision takes its descendants with it (they follow it in document order)
                cur_old, cur_new = None, None
                for x in u["subs"]:
                    if id(x) in renamed:
                        cur_old, cur_new = x["path"], renamed[id(x)]
                        x["path"] = cur_new
                        x["superseded_designation"] = True
                    elif cur_old and x["path"].startswith(cur_old + "/") and x["status"] != "inForce":
                        x["path"] = cur_new + x["path"][len(cur_old):]
                        x["superseded_designation"] = True
                    else:
                        cur_old = None
        # the id map pointed each element at the uid it had when read: re-point the renamed ones
        ren = {u["xml_id"]: u["uid"] for u in self.units if u.get("superseded_number")}
        if ren:
            owner = {}
            for u in self.units:
                for s_ in u["subs"]:
                    if s_.get("xml_id"):
                        owner[s_["xml_id"]] = u["uid"]
            for xid, m in self.idmap.items():
                if xid in ren:
                    m["uid"] = ren[xid]
                elif xid in owner:
                    m["uid"] = owner[xid]

    def where(self, e: ET.Element) -> dict:
        """The unit and subdivision path that hold element `e` (by its nearest ancestor with an id in idmap)."""
        x: ET.Element | None = e
        while x is not None:
            i = x.get("id")
            if i and i in self.idmap and x is not e:
                m = self.idmap[i]
                return {"uid": m["uid"], "path": m["path"]}
            if x.tag in ("prov", "subprov", "label-para") and id(x) in self._paths:
                uid, path = self._paths[id(x)]
                return {"uid": uid, "path": path}
            x = self.parent.get(x)
        return {"uid": None, "path": None}

    _paths: dict[int, tuple[str, str]] = {}

    def unit(self, e: ET.Element, kind: str) -> None:
        lab = label_of(e)
        sch = self.schedule_of(e)
        if sch is not None:
            sp = self.schedule_part(e)
            uid, ukind = f"sch{sch}/" + (f"pt{sp}/" if sp else "") + f"c{lab}", "clause"
        else:
            uid, ukind = ("s" if kind == "act" else "r") + lab, ("section" if kind == "act" else "regulation")
        status = self.status_of(e)
        u = {"uid": uid, "kind": ukind, "label": lab, "heading": clean(e.findtext("heading")), "status": status,
             "xml_id": e.get("id"), "schedule": sch, "parts": self.parts_of(e), "subs": [], "text": "",
             "part_headings": self.part_headings(e)}
        self._paths[id(e)] = (uid, "")
        if e.get("id"):
            self.idmap[e.get("id")] = {"uid": uid, "path": "", "tag": "prov", "label": lab}
        body = e.find("prov.body")
        own = []
        if body is not None:
            for sp in body:
                if sp.tag == "subprov":
                    self.sub(u, sp, [])
                elif sp.tag not in SKIP:
                    own.append(words(sp))
        u["text"] = clean(u["text"] + " " + " ".join(own))
        self.units.append(u)

    def sub(self, u: dict, e: ET.Element, prefix: list[str]) -> None:
        lab = label_of(e)
        if e.tag == "subprov" and lab == "":
            path = list(prefix)  # an unnumbered subsection: the unit's own words
        else:
            path = prefix + [lab]
        p = "/".join(path)
        self._paths[id(e)] = (u["uid"], p)
        if e.get("id"):
            self.idmap[e.get("id")] = {"uid": u["uid"], "path": p, "tag": e.tag, "label": lab}
        own: list[str] = []
        nested: list[tuple[ET.Element, str | None]] = []
        defs: list[ET.Element] = []
        for para in e.findall("para"):
            own.append(words(para))
            for x in para.iter():
                if x.tag == "label-para" and self._direct_sub(x, e):
                    nested.append((x, self._def_between(x, e)))
                if x.tag == "def-para" and self._direct_sub(x, e):
                    defs.append(x)
        status = self.status_of(e)
        if p == "":
            u["text"] = clean(u["text"] + " " + " ".join(own))
        else:
            u["subs"].append({"path": p, "label": lab, "status": status, "xml_id": e.get("id"),
                              "text": clean(" ".join(own)), "level": e.tag})
        for x in defs:
            # a definition is cited as "definition of X" and its paragraphs sit below it
            term = self.term_of(x)
            dp = path + [f"def[{term}]"]
            self._paths[id(x)] = (u["uid"], "/".join(dp))
            self.defn(u, "/".join(dp), x)
            u["subs"].append({"path": "/".join(dp), "label": f"def[{term}]", "status": self.status_of(x),
                              "xml_id": x.get("id"), "level": "def-para",
                              "text": clean(" ".join(words(pp) for pp in x.findall("para")))})
        for x, term in nested:
            self.sub(u, x, path + ([f"def[{term}]"] if term else []))

    @staticmethod
    def term_of(x: ET.Element) -> str:
        t = x.find(".//def-term")
        return clean("".join(t.itertext())) if t is not None else ""

    def _def_between(self, x: ET.Element, owner: ET.Element) -> str | None:
        y = self.parent.get(x)
        while y is not None and y is not owner:
            if y.tag == "def-para":
                return self.term_of(y)
            y = self.parent.get(y)
        return None

    def _direct_sub(self, x: ET.Element, owner: ET.Element) -> bool:
        """`x` sits in `owner` with no subprov/label-para between them (a def-para may be between)."""
        y = self.parent.get(x)
        while y is not None and y is not owner:
            if y.tag in ("subprov", "label-para", "amend", "form"):
                return False
            y = self.parent.get(y)
        return y is owner

    def defn(self, u: dict, path: str, x: ET.Element) -> None:
        terms = [clean("".join(t.itertext())) for t in x.iter("def-term")]
        text = clean(" ".join(clean("".join(t.itertext())) for t in x.iter("text")))
        if x.get("id"):
            self.idmap[x.get("id")] = {"uid": u["uid"], "path": path, "tag": "def-para", "label": path.split("/")[-1]}
        self.defs.append({"uid": u["uid"], "path": path, "terms": terms, "text": text, "xml_id": x.get("id")})

    def link(self, e: ET.Element) -> None:
        at = self.where(e)
        cit = self.parent.get(e)
        # the whole citation's words (a link may cover only part of them: "section 236 of the ... Act")
        cwords = clean("".join(cit.itertext())) if cit is not None and cit.tag == "citation" else ""
        self.links.append({"tag": e.tag, "href": e.get("href"), "id": e.get("id"),
                           "words": clean("".join(e.itertext())), "citation": cwords,
                           "uid": at["uid"], "path": at["path"],
                           "in_form": self.inside(e, {"form"}),
                           "in_empowering": self.inside(e, {"empowering-prov"})})


def main() -> None:
    corpus = json.loads((ROOT / "corpus.json").read_text())
    out = ROOT / "build"
    out.mkdir(exist_ok=True)
    for inst in corpus:
        p = Parser(inst["key"], ROOT / "src" / f"{inst['key']}.xml")
        Parser._paths = {}
        d = p.run()
        (out / f"{inst['key']}.json").write_text(json.dumps(d, ensure_ascii=False, indent=0))
        n_sub = sum(len(u["subs"]) for u in d["units"])
        live = sum(1 for u in d["units"] if u["status"] == "inForce")
        print(f"{inst['key']:6} units {len(d['units']):5} (in force {live:4})  subs {n_sub:5}  defs {len(d['defs']):4}"
              f"  links {len(d['links']):5}  editorial {len(d['editorial'])}", file=sys.stderr)


if __name__ == "__main__":
    main()
