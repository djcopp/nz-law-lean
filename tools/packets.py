"""Write the reading packets: each instrument's in-force words, unit by unit, with exact subdivision paths.

  build/reading/full/<key>.md     the whole instrument (for looking up a provision a chunk cites)
  build/reading/<chunk>.md        chunks of about CHUNK characters, each opening with the instrument's
                                  interpretation provisions so a reader has the definitions in view
  build/reading/chunks.json       the chunk list
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "reading"
CHUNK = 70_000
sys.path.insert(0, str(ROOT / "tools"))
from check import cite  # noqa: E402


def render(d: dict, u: dict) -> str:
    lines = [f"### {cite(d, u['uid'])} — {u['heading']}  [uid={u['uid']}]"]
    if u["text"]:
        lines.append(f"  () {u['text']}")
    for s in u["subs"]:
        if s["status"] != "inForce":
            lines.append(f"  ({s['path']}) [{s['status']}]")
            continue
        if s["path"].split("/")[-1].startswith("def[") and s["text"]:
            lines.append(f"  ({s['path']}) {s['text']}")
        elif s["text"]:
            lines.append(f"  ({s['path']}) {s['text']}")
    return "\n".join(lines)


def main():
    corpus = json.loads((ROOT / "corpus.json").read_text())
    (OUT / "full").mkdir(parents=True, exist_ok=True)
    chunks = []
    for c in corpus:
        d = json.loads((ROOT / "build" / f"{c['key']}.json").read_text())
        live = [u for u in d["units"] if u["status"] == "inForce" and not u.get("superseded_number")]
        head = f"# {d['title']} (as at {d['as_at']})\n"
        body = [render(d, u) for u in live]
        (OUT / "full" / f"{c['key']}.md").write_text(head + "\n\n".join(body) + "\n")
        interp = [render(d, u) for u in live if re.search(r"^(Interpretation|Interpretation of)", u["heading"])
                  and "/" not in u["uid"]][:1]
        preface = ("\n\n".join(interp) + "\n\n---- (the interpretation provision above is context; read the units "
                   "below)\n\n") if interp else ""
        cur, size, n = [], 0, 0
        for u, txt in zip(live, body):
            if size + len(txt) > CHUNK and cur:
                n += 1
                chunks.append((f"{c['key']}-{n:02d}", c["key"], cur))
                cur, size = [], 0
            cur.append((u["uid"], txt))
            size += len(txt)
        if cur:
            n += 1
            chunks.append((f"{c['key']}-{n:02d}", c["key"], cur))
        for name, key, items in chunks:
            if key != c["key"]:
                continue
            (OUT / f"{name}.md").write_text(head + "\n" + preface + "\n\n".join(t for _, t in items) + "\n")
    meta = [{"chunk": n, "inst": k, "units": [uid for uid, _ in items],
             "chars": sum(len(t) for _, t in items)} for n, k, items in chunks]
    (OUT / "chunks.json").write_text(json.dumps(meta, indent=1))
    for m in meta:
        print(f"{m['chunk']:10} {len(m['units']):4} units {m['chars']:7} chars", file=sys.stderr)


if __name__ == "__main__":
    main()
