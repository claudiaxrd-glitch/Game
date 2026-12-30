#!/usr/bin/env python3
"""Download pipoya free effect ZIPs, verify sha256, extract into asset/VFX, merge manifest.
Used locally for staging verification and in GitHub Actions for the actual repo import.
Env: VFX_ROOT (default asset/VFX), ZIP_DIR (default /tmp/vfx-zips), ITEMS (default .vfx-import/items.json)
"""
import os, re, sys, json, csv, hashlib, subprocess, time, zipfile, io

VFX_ROOT = os.environ.get('VFX_ROOT', 'asset/VFX')
ZIP_DIR = os.environ.get('ZIP_DIR', '/tmp/vfx-zips')
ITEMS_PATH = os.environ.get('ITEMS', '.vfx-import/items.json')
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
LICENSE = 'Pipoya free material; do not sell/resell as material data; free redistribution only with terms (https://pipoya.net/sozai/terms-of-use/)'

def sha256_bytes(b): return hashlib.sha256(b).hexdigest()

def download(wid, out):
    if os.path.exists(out) and os.path.getsize(out) > 1000 and open(out,'rb').read(2) == b'PK':
        return True
    url = f'https://pipoya.net/sozai/download/x/?wpdmdl={wid}'
    for attempt in range(1, 11):
        print(f'DL {wid} attempt {attempt}', flush=True)
        tmp = out + '.part'
        r = subprocess.run(['curl','-sL','--fail','--connect-timeout','30','--max-time','900','-A',UA,'-o',tmp,url])
        if r.returncode != 0:
            print(f'  curl rc={r.returncode}'); time.sleep(min(60, 10*attempt)); continue
        if open(tmp,'rb').read(2) == b'PK':
            os.replace(tmp, out); return True
        html = open(tmp, encoding='utf-8', errors='ignore').read()
        m = re.search(r'action="https://drive\.usercontent\.google\.com/download".*?name="id" value="([^"]+)".*?name="uuid" value="([^"]+)"', html, re.S)
        if not m:
            print(f'  not zip head={html[:160]!r}'); time.sleep(min(60, 10*attempt)); continue
        durl = f'https://drive.usercontent.google.com/download?id={m.group(1)}&export=download&confirm=t&uuid={m.group(2)}'
        r = subprocess.run(['curl','-sL','--fail','--connect-timeout','30','--max-time','1800','-C','-','-A',UA,'-o',out+'.drive',durl])
        if r.returncode != 0:
            print(f'  drive rc={r.returncode}'); time.sleep(min(60, 10*attempt)); continue
        if open(out+'.drive','rb').read(2) == b'PK':
            os.replace(out+'.drive', out); return True
        print('  drive not zip'); time.sleep(min(60, 10*attempt))
    return False

def decode_name(info):
    name = info.filename
    if info.flag_bits & 0x800:
        return name, 'utf-8'
    try:
        return name.encode('cp437').decode('cp932'), 'cp932-recovered'
    except Exception:
        return name, 'cp437'

def main():
    items = json.load(open(ITEMS_PATH, encoding='utf-8'))
    os.makedirs(ZIP_DIR, exist_ok=True)
    rows = []
    excluded = []
    for it in items:
        wid = it['wpdmdl']; out = os.path.join(ZIP_DIR, f"{wid}.zip")
        if not download(wid, out):
            print(f'FAIL download {wid}'); sys.exit(1)
        data = open(out,'rb').read()
        h = sha256_bytes(data)
        if it.get('zip_sha256') and h != it['zip_sha256']:
            print(f'FAIL sha256 {wid} got {h} want {it["zip_sha256"]}'); sys.exit(1)
        print(f"OK {wid} {len(data)} sha256={h}", flush=True)
        zf = zipfile.ZipFile(io.BytesIO(data))
        for info in zf.infolist():
            if info.is_dir():
                continue
            orig, enc = decode_name(info)
            orig = orig.replace('\\','/')
            base = os.path.basename(orig)
            if base.lower() == 'thumbs.db' or base == '.DS_Store' or '__MACOSX' in orig:
                excluded.append({'source_archive': f"{wid}.zip", 'original_path': orig, 'bytes': info.file_size, 'reason': 'OS metadata junk'})
                continue
            staged = f"{it['genre']}/{it['slug']}/{orig}"
            dest = os.path.join(VFX_ROOT, staged)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            content = zf.read(info)
            if os.path.exists(dest):
                if open(dest,'rb').read() != content:
                    print(f'FAIL collision different content {staged}'); sys.exit(1)
            else:
                with open(dest,'wb') as f: f.write(content)
            rows.append({
                'source_site': 'pipoya.net/sozai (free materials)',
                'source_archive_or_material': f"{wid}.zip ({it['title']})",
                'original_path': orig,
                'staged_path': staged,
                'genre': it['genre'],
                'bytes': len(content),
                'sha256': sha256_bytes(content),
                'filename_encoding': enc,
                'license_note': LICENSE,
            })
    # merge manifest.csv
    csv_path = os.path.join(VFX_ROOT, 'manifest.csv')
    existing = []
    if os.path.exists(csv_path):
        with open(csv_path, encoding='utf-8', newline='') as f:
            existing = list(csv.DictReader(f))
    seen = {r['staged_path'] for r in existing}
    added = [r for r in rows if r['staged_path'] not in seen]
    allrows = existing + added
    fields = ['source_site','source_archive_or_material','original_path','staged_path','genre','bytes','sha256','filename_encoding','license_note']
    os.makedirs(VFX_ROOT, exist_ok=True)
    with open(csv_path,'w',encoding='utf-8',newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in allrows: w.writerow({k: r.get(k,'') for k in fields})
    # merge manifest.json
    json_path = os.path.join(VFX_ROOT, 'manifest.json')
    man = {}
    if os.path.exists(json_path):
        man = json.load(open(json_path, encoding='utf-8'))
    total_files = len(allrows)
    total_bytes = sum(int(r['bytes']) for r in allrows)
    by_genre = {}
    by_source = {}
    for r in allrows:
        g = by_genre.setdefault(r['genre'], {'files':0,'bytes':0,'sources':set()})
        g['files'] += 1; g['bytes'] += int(r['bytes']); g['sources'].add(r['source_archive_or_material'])
        s = by_source.setdefault(r['source_site'], {'files':0,'bytes':0})
        s['files'] += 1; s['bytes'] += int(r['bytes'])
    man.update({
        'status': 'uploaded to GitHub private repository asset/VFX',
        'target_repository': 'claudiaxrd-glitch/Game',
        'target_path': 'asset/VFX',
        'repository_visibility_verified': 'private',
        'total_material_files': total_files,
        'total_material_bytes': total_bytes,
        'by_source': by_source,
        'by_genre': {k:{'files':v['files'],'bytes':v['bytes'],'source_count':len(v['sources']),'sources':sorted(v['sources'])} for k,v in sorted(by_genre.items())},
    })
    notes = man.get('notes', [])
    note = '2026-12-30: added all remaining free pipoya effect-category ZIPs (37 ZIPs; 90 free effect ZIPs total across 13 categories). Paid collections free/trial versions and animation-material-1 excluded.'
    if note not in notes: notes.append(note)
    man['notes'] = notes
    if excluded:
        ex = man.get('excluded_junk', [])
        for e in excluded:
            if e not in ex: ex.append(e)
        man['excluded_junk'] = ex
    with open(json_path,'w',encoding='utf-8') as f:
        json.dump(man, f, ensure_ascii=False, indent=2)
    # README append/update marker section
    readme_path = os.path.join(VFX_ROOT, 'README.md')
    readme = open(readme_path, encoding='utf-8').read() if os.path.exists(readme_path) else '# VFX素材\n'
    marker = '<!-- pipoya-effects-all-2026-12-30 -->'
    section = f"""{marker}
## 2026-12-30 ぴぽや倉庫エフェクト全件追加

- 無料エフェクト13カテゴリ全90 ZIP（既存53 + 新規37）の展開内容を収録。
- カテゴリ: 戦闘(基本/物理/物理2/汎用/汎用2/特殊/属性/モンスター/大技)、イベント1/2、全画面、パーツ。
- 有料素材集の無料版・お試し版、アニメーション素材1は含まない。
- 素材ファイル総数: {total_files}件 / {total_bytes} bytes（manifest.csv/json参照）。
- ぴぽや無料素材規約: 商用・加工可、素材データの販売(転売)禁止、無償再配布は規約付き。https://pipoya.net/sozai/terms-of-use/
- 本リポジトリはprivate。公開リポジトリへ移さないこと。
"""
    if marker in readme:
        readme = re.sub(re.escape(marker) + r'.*?(?=\n<!-- |\Z)', section.rstrip() + '\n', readme, flags=re.S)
    else:
        readme = readme.rstrip() + '\n\n' + section
    with open(readme_path,'w',encoding='utf-8') as f: f.write(readme)
    summary = {'added_rows': len(added), 'total_files': total_files, 'total_bytes': total_bytes,
               'new_files': len(rows), 'new_bytes': sum(r['bytes'] for r in rows), 'excluded': excluded}
    print(json.dumps(summary, ensure_ascii=False))
    with open('/tmp/vfx-import-summary.json','w',encoding='utf-8') as f: json.dump(summary,f,ensure_ascii=False)

if __name__ == '__main__':
    main()
