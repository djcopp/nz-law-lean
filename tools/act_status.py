"""Look up the status of every enactment the corpus names, on legislation.govt.nz (title search).

Input: build/act_mentions.json (title -> places), from the title screen in tools/screen_titles.py.
Output: data/act_status.json: title -> {status, href, as_seen}. Cached: a title already looked up is not fetched again.
"""
import html, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def lookup(title: str):
    params = [("as[t]", title), ("as[ty][]", "act"), ("as[ty][]", "secondary_legislation"),
              ("as[ast][]", "in_force"), ("as[ast][]", "repealed"), ("as[ast][]", "not_yet_in_force")]
    url = "https://www.legislation.govt.nz/items/?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "nz-law-lean/0.1"})
    s = urllib.request.urlopen(req, timeout=60).read().decode()
    hits = []
    for c in s.split("legislation-card card")[1:]:
        t = re.search(r'href="([^"]+)">\s*<h3[^>]*>([^<]+)</h3>', c)
        if not t:
            continue
        badges = [b.strip() for b in re.findall(r'badge-component\s*"\s*>\s*([^<]+)<', c)]
        hits.append({"title": html.unescape(t.group(2).strip()), "href": t.group(1), "badges": badges})
    norm = lambda x: re.sub(r"[\s’']+", " ", x.lower()).strip()
    exact = [h for h in hits if norm(h["title"]) == norm(title)]
    return exact, hits[:5]


def main():
    mentions = json.loads((ROOT / "build" / "act_mentions.json").read_text())
    out_p = ROOT / "data" / "act_status.json"
    cache = json.loads(out_p.read_text()) if out_p.exists() else {}
    for title in sorted(mentions):
        if title in cache:
            continue
        exact, top = lookup(title)
        if exact:
            b = exact[0]["badges"]
            st = "repealed" if "Repealed" in b else "revoked" if "Revoked" in b else "expired" if "Expired" in b \
                else "in force" if "In force" in b else "not yet in force" if any("Not yet" in x for x in b) else "?"
            cache[title] = {"status": st, "href": exact[0]["href"], "badges": b}
        else:
            cache[title] = {"status": "not found", "near": [h["title"] for h in top]}
        print(f"{cache[title]['status']:>12}  {title}", file=sys.stderr)
        time.sleep(0.4)
    out_p.write_text(json.dumps(cache, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
