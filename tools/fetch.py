"""Fetch the official XML of each instrument in corpus.json from legislation.govt.nz (PCO).

Writes src/<key>.xml and src/lock.json (as-at date, URL, sha256 of each file). Sources are not kept in git;
the lock file is, so a rebuild can say whether it read the same text.
"""
import hashlib, json, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://www.legislation.govt.nz/"


def main() -> None:
    corpus = json.loads((ROOT / "corpus.json").read_text())
    src = ROOT / "src"
    src.mkdir(exist_ok=True)
    lock = {}
    for inst in corpus:
        url = f"{BASE}{inst['path']}/en/latest.xml"
        req = urllib.request.Request(url, headers={"User-Agent": "nz-law-lean/0.1"})
        data = urllib.request.urlopen(req, timeout=120).read()
        head = data[:2000].decode("utf-8", "replace")
        as_at = re.search(r'date\.as\.at="([^"]+)"', head)
        (src / f"{inst['key']}.xml").write_bytes(data)
        lock[inst["key"]] = {
            "url": url,
            "as_at": as_at.group(1) if as_at else None,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
        }
        print(f"{inst['key']:6} {lock[inst['key']]['as_at']}  {len(data):>9}  {inst['title']}", file=sys.stderr)
        time.sleep(0.5)
    (src / "lock.json").write_text(json.dumps(lock, indent=1) + "\n")
    (ROOT / "data" / "sources.lock.json").write_text(json.dumps(lock, indent=1) + "\n")


if __name__ == "__main__":
    main()
