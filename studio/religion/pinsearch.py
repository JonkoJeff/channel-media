"""Candidate pins for a Belief Through Time episode: public-domain / CC0 only (Wikimedia Commons + The Met Open Access).
python3 pinsearch.py <queries.txt> <outdir>   queries.txt: one 'name | query' per line ('name | met: query' = The Met)
-> outdir/<name>_<n>.jpg (1920x1080), credits.json, sheet.jpg. Look at the sheet, copy the good ones to pins/<ep>/ (see .github/workflows/pins.yml)."""
import html, io, json, os, re, sys, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageOps
UA = {"User-Agent": "pinsearch/1.0 (public-domain still search)"}; N = 4
def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e: err = e; time.sleep(3 + 4 * i)
    raise err
def commons(q):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=50, prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=1920, format="json"))
    for p in sorted(json.loads(get(u)).get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {}); lic = md.get("LicenseShortName", {}).get("value", "")
        if re.match(r"(?i)(public domain|pd\b|cc0|cc-0)", lic) and ii.get("width", 0) >= 1200 and ii.get("width", 0) >= ii.get("height", 1) and ii.get("thumburl"):
            yield ii["thumburl"], f"{p['title'][5:]} - {re.sub('<[^>]+>', '', html.unescape(md.get('Artist', {}).get('value', '')))[:80].strip() or 'unknown'} - {lic} - {ii.get('descriptionurl')}"
def met(q):
    ids = json.loads(get("https://collectionapi.metmuseum.org/public/collection/v1/search?hasImages=true&isPublicDomain=true&q=" + urllib.parse.quote(q))).get("objectIDs") or []
    for i in ids[:8]:
        o = json.loads(get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}"))
        if o.get("isPublicDomain") and o.get("primaryImageSmall"): yield o["primaryImage"] or o["primaryImageSmall"], f"{o.get('title')} - {o.get('culture') or o.get('artistDisplayName') or 'unknown'} - The Met Open Access (CC0) - {o.get('objectURL')}"
out = sys.argv[2]; os.makedirs(out, exist_ok=True); cred = {}; seen = set()
for ln in open(sys.argv[1], encoding="utf-8"):
    if "|" not in ln: continue
    name, q = [x.strip() for x in ln.split("|", 1)]; n = 0
    try:
        for url, at in (met(q[4:].strip()) if q.startswith("met:") else commons(q)):
            if url in seen: continue
            seen.add(url)
            try: im = Image.open(io.BytesIO(get(url))).convert("RGB")
            except Exception as e: print("skip", at[:60], str(e)[:60]); continue
            n += 1; fn = f"{name}_{n}.jpg"; ImageOps.fit(im, (1920, 1080), centering=(0.5, 0.4)).save(os.path.join(out, fn), quality=86); cred[fn] = at; time.sleep(0.5)
            if n >= N: break
    except Exception as e: print("query failed", q, str(e)[:80])
    print(name, n, flush=True)
json.dump(cred, open(os.path.join(out, "credits.json"), "w"), indent=1, ensure_ascii=False)
fs = sorted(cred); W, H, C = 400, 225, 6; sheet = Image.new("RGB", (W * C, H * (-(-len(fs) // C) or 1)))
for i, f in enumerate(fs):
    im = Image.open(os.path.join(out, f)).resize((W, H)); ImageDraw.Draw(im).text((6, 6), f, fill="yellow", stroke_width=2, stroke_fill="black"); sheet.paste(im, (i % C * W, i // C * H))
sheet.save(os.path.join(out, "sheet.jpg"), quality=85)
