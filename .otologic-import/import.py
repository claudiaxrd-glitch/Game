#!/usr/bin/env python3
"""Import OtoLogic free SE MP3s (motion minus 5 categories + all attack) into asset/audio/se/otologic.

Runs on GitHub Actions. Crawls the official site menu, enumerates subcategories,
downloads ZIP/MP3 download links from each subcategory page, extracts MP3 only,
writes manifest/README with CC BY 4.0 credit, and a machine-readable report.
Fails loudly (nonzero, report written) if menu parsing looks incomplete, so a
partial import is never committed as complete.
"""
import csv, hashlib, html, io, json, os, re, sys, time, urllib.parse, urllib.request, zipfile
from html.parser import HTMLParser

BASE = "https://otologic.jp"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept-Language": "ja"}
EXCLUDE_MOTION = {"アニメモーション", "スライド", "吹き飛ぶ", "落下", "食べる"}
FOLDERS = {"モーション": "motion", "攻撃・格闘": "attack"}
DEST = "asset/audio/se/otologic"
REPORT = {"pages_fetched": [], "menu": {}, "included": {}, "excluded": [], "downloads": [],
          "failures": [], "non_mp3": [], "duplicates": []}

def fetch(url, binary=False, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            time.sleep(0.7)
            return data if binary else data.decode("utf-8", "ignore")
        except Exception as e:
            last = e
            print(f"fetch retry {i+1} {url}: {e}", flush=True)
            time.sleep(5 * (i + 1))
    raise RuntimeError(f"fetch failed {url}: {last}")

class MenuParser(HTMLParser):
    """Collect anchors with ancestor <li> direct texts (menu grouping)."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []          # list of dicts {tag, text_parts, href}
        self.anchors = []        # {href, text, ancestors:[li texts]}
        self.media = []          # src/href/data-* ending zip/mp3/wav/ogg
        self.title = ""
        self._in_title = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for k, v in a.items():
            if v and re.search(r"\.(zip|mp3|wav|ogg)(\?|$)", v, re.I):
                self.media.append(v)
        if tag == "title":
            self._in_title = True
        if tag in ("li", "a", "ul", "ol", "div", "nav"):
            self.stack.append({"tag": tag, "text": [], "href": a.get("href", "")})
    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        # pop to matching tag
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]["tag"] == tag:
                node = self.stack[i]
                ancestors = ["".join(n["text"]).strip() for n in self.stack[:i] if n["tag"] == "li"]
                del self.stack[i:]
                if tag == "a" and node["href"]:
                    self.anchors.append({"href": node["href"],
                                         "text": "".join(node["text"]).strip(),
                                         "ancestors": ancestors})
                break
    def handle_data(self, data):
        if self._in_title:
            self.title += data
        for n in self.stack:
            if n["tag"] in ("li", "a"):
                n["text"].append(data)

def parse_page(url):
    text = fetch(url)
    REPORT["pages_fetched"].append({"url": url, "bytes": len(text.encode())})
    p = MenuParser(); p.feed(text)
    return text, p

def clean(s):
    return re.sub(r"\s+", " ", html.unescape(s or "")).strip()

def main():
    # 1. Enumerate menu from homepage + a known SE page (menu is site-wide).
    menu = {}   # folder_jp -> {subcategory_jp: page_url}
    all_anchors = []
    for seed in [BASE + "/", BASE + "/free/se/cut01.html", BASE + "/free/se/motion-slam01.html"]:
        try:
            _, p = parse_page(seed)
        except Exception as e:
            REPORT["failures"].append({"seed": seed, "error": str(e)}); continue
        all_anchors += p.anchors
        print(seed, "anchors", len(p.anchors), "media", len(p.media), flush=True)
    for a in all_anchors:
        href = urllib.parse.urljoin(BASE + "/", a["href"])
        if "/free/se/" not in href or not href.endswith(".html"):
            continue
        text = clean(a["text"])
        if not text or text in FOLDERS:
            continue
        for anc in a["ancestors"]:
            anc = clean(anc)
            for folder in FOLDERS:
                if anc.startswith(folder):
                    menu.setdefault(folder, {})[text] = href
    REPORT["menu"] = {k: sorted(v) for k, v in menu.items()}
    print(json.dumps(REPORT["menu"], ensure_ascii=False, indent=1), flush=True)

    motion = menu.get("モーション", {})
    attack = menu.get("攻撃・格闘", {})
    if len(motion) < 6 or len(attack) < 3:
        REPORT["error"] = f"menu parse incomplete: motion={len(motion)} attack={len(attack)}"
        # dump anchor sample for diagnosis
        REPORT["anchor_sample"] = all_anchors[:300]
        os.makedirs(DEST, exist_ok=True)
        json.dump(REPORT, open(f"{DEST}/import-report.json", "w"), ensure_ascii=False, indent=1)
        print(REPORT["error"]); return 2

    included = {}
    for folder, subs in menu.items():
        for sub, url in sorted(subs.items()):
            if folder == "モーション" and sub in EXCLUDE_MOTION:
                REPORT["excluded"].append({"folder": folder, "subcategory": sub, "url": url})
            else:
                included.setdefault(folder, {})[sub] = url
    REPORT["included"] = {k: sorted(v) for k, v in included.items()}
    missing_excl = EXCLUDE_MOTION - set(motion)
    if missing_excl:
        REPORT["excluded_not_found_in_menu"] = sorted(missing_excl)

    # 2. Download from each subcategory page.
    rows, seen_hash = [], {}
    for folder, subs in included.items():
        fslug = FOLDERS[folder]
        for sub, page_url in sorted(subs.items()):
            try:
                _, p = parse_page(page_url)
            except Exception as e:
                REPORT["failures"].append({"page": page_url, "error": str(e)}); continue
            links = []
            for a in p.anchors:
                u = urllib.parse.urljoin(page_url, a["href"])
                if re.search(r"\.(zip|mp3|wav|ogg)(\?|$)", u, re.I):
                    links.append(u)
            for m in p.media:
                links.append(urllib.parse.urljoin(page_url, m))
            links = sorted(set(links))
            print(folder, sub, page_url, "links", len(links), flush=True)
            if not links:
                REPORT["failures"].append({"page": page_url, "error": "no download links found"})
            for u in links:
                ext = re.search(r"\.(zip|mp3|wav|ogg)", u, re.I).group(1).lower()
                if ext in ("wav", "ogg"):
                    REPORT["non_mp3"].append({"page": page_url, "url": u}); continue
                try:
                    data = fetch(u, binary=True)
                except Exception as e:
                    REPORT["failures"].append({"url": u, "error": str(e)}); continue
                files = []
                if ext == "zip":
                    try:
                        with zipfile.ZipFile(io.BytesIO(data)) as z:
                            for info in z.infolist():
                                if info.is_dir():
                                    continue
                                name = info.filename
                                try:
                                    name = name.encode("cp437").decode("cp932")
                                except Exception:
                                    pass
                                if name.lower().endswith(".mp3"):
                                    files.append((os.path.basename(name), z.read(info)))
                                else:
                                    REPORT["non_mp3"].append({"page": page_url, "zip": u, "entry": name})
                    except Exception as e:
                        REPORT["failures"].append({"url": u, "error": f"zip: {e}"}); continue
                else:
                    files.append((os.path.basename(urllib.parse.urlparse(u).path), data))
                for fname, raw in files:
                    if not raw[:3] == b"ID3" and raw[:2] not in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
                        REPORT["failures"].append({"url": u, "file": fname, "error": "not mp3 magic"})
                        continue
                    rel = f"{DEST}/{fslug}/{sub}/{fname}"
                    os.makedirs(os.path.dirname(rel), exist_ok=True)
                    if os.path.exists(rel) and open(rel, "rb").read() != raw:
                        stem, e2 = os.path.splitext(fname)
                        rel = f"{DEST}/{fslug}/{sub}/{stem}-{hashlib.sha256(raw).hexdigest()[:8]}{e2}"
                    with open(rel, "wb") as f:
                        f.write(raw)
                    sha = hashlib.sha256(raw).hexdigest()
                    if sha in seen_hash:
                        REPORT["duplicates"].append({"path": rel, "same_as": seen_hash[sha]})
                    else:
                        seen_hash[sha] = rel
                    rows.append({"path": rel, "folder": folder, "subcategory": sub,
                                 "filename": os.path.basename(rel), "bytes": len(raw),
                                 "sha256": sha, "source_page": page_url, "source_url": u,
                                 "credit": "効果音: OtoLogic (https://otologic.jp)",
                                 "license": "CC BY 4.0"})
                    REPORT["downloads"].append(rel)
    if REPORT["failures"]:
        os.makedirs(DEST, exist_ok=True)
        json.dump(REPORT, open(f"{DEST}/import-report.json", "w"), ensure_ascii=False, indent=1)
        print("FAILURES:", json.dumps(REPORT["failures"], ensure_ascii=False)); return 3
    if len(rows) < 50:
        REPORT["error"] = f"suspiciously few mp3: {len(rows)}"
        json.dump(REPORT, open(f"{DEST}/import-report.json", "w"), ensure_ascii=False, indent=1)
        print(REPORT["error"]); return 4

    # 3. Manifest + README + credit.
    rows.sort(key=lambda r: r["path"])
    with open(f"{DEST}/manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    json.dump(rows, open(f"{DEST}/manifest.json", "w"), ensure_ascii=False, indent=1)
    total = sum(r["bytes"] for r in rows)
    by = {}
    for r in rows:
        by.setdefault(f"{r['folder']}/{r['subcategory']}", 0); by[f"{r['folder']}/{r['subcategory']}"] += 1
    readme = f"""# OtoLogic 効果音素材

効果音: OtoLogic (https://otologic.jp) — CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
利用規約: https://otologic.jp/free/license.html （クレジット表示で無料・商用利用・改変可）

- 収録: モーション（アニメモーション／スライド／吹き飛ぶ／落下／食べる を除外）と攻撃・格闘の全サブカテゴリのMP3
- ファイル数: {len(rows)}件 / {total} bytes（カテゴリ別に配置、重複もカテゴリ毎に保持。詳細は manifest.csv / manifest.json）
- カテゴリ別件数:
""" + "\n".join(f"  - {k}: {v}" for k, v in sorted(by.items())) + """
- 本リポジトリはprivate。公開時は上記クレジットを作品に表示すること。
"""
    open(f"{DEST}/README.md", "w", encoding="utf-8").write(readme)
    top = "asset/audio/se/README.md"
    if os.path.exists(top):
        cur = open(top, encoding="utf-8").read()
        if "otologic" not in cur.lower():
            open(top, "a", encoding="utf-8").write(
                f"\n\n## OtoLogic 追加分（2026-12-30）\n\n- `otologic/` にモーション（指定5カテゴリ除外）と攻撃・格闘のMP3 {len(rows)}件。\n"
                "- 効果音: OtoLogic (https://otologic.jp) — CC BY 4.0。詳細は `otologic/README.md`。\n")
    REPORT["total_files"] = len(rows); REPORT["total_bytes"] = total; REPORT["by_category"] = by
    json.dump(REPORT, open(f"{DEST}/import-report.json", "w"), ensure_ascii=False, indent=1)
    print(f"OK {len(rows)} mp3, {total} bytes"); return 0

if __name__ == "__main__":
    sys.exit(main())
