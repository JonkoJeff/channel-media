"""Candidate pins for a Belief Through Time episode: public-domain / CC0 only (Wikimedia Commons; the old Met API answers 410 since Dec 2026).
python3 pinsearch.py <queries.txt> <outdir>   queries.txt: one 'name | query' per line
-> outdir/<name>_<n>.jpg (1920x1080), credits.json, sheet.jpg. Look at the sheet, copy the good ones to pins/<ep>/ (see .github/workflows/pins.yml)."""
import html, io, json, os, re, sys, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageOps
UA = {"User-Agent": "pinsearch/1.0 (public-domain still search)"}; N = 3
def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e: err = e; time.sleep(15 * (i + 1))
    raise err
def commons(q):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", generator="search", gsrsearch=q + " filetype:bitmap haswbstatement:P6216=Q19652|P275=Q6938433", gsrnamespace=6, gsrlimit=50, prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=1920, format="json"))
    for i in range(6):   # rate limit comes back as HTTP 200 with an "error" body
        r = json.loads(get(u))
        if "error" not in r: break
        print("api:", r["error"].get("code"), r["error"].get("info", "")[:90]); time.sleep(20 * (i + 1))
    if "query" not in r: print("no hits:", q, list(r))
    for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {}); lic = md.get("LicenseShortName", {}).get("value", "")
        if re.match(r"(?i)(public domain|pd\b|cc0|cc-0)", lic) and ii.get("width", 0) >= 1200 and ii.get("width", 0) >= ii.get("height", 1) and ii.get("thumburl"):
            yield ii["thumburl"], f"{p['title'][5:]} - {re.sub('<[^>]+>', '', html.unescape(md.get('Artist', {}).get('value', '')))[:80].strip() or 'unknown'} - {lic} - {ii.get('descriptionurl')}"
out = sys.argv[2]; os.makedirs(out, exist_ok=True); cred = {}; seen = set()
for ln in open(sys.argv[1], encoding="utf-8"):
    if "|" not in ln: continue
    name, q = [x.strip() for x in ln.split("|", 1)]; n = 0
    try:
        for url, at in commons(q):
            if url in seen: continue
            seen.add(url)
            try: im = Image.open(io.BytesIO(get(url))).convert("RGB")
            except Exception as e: print("skip", at[:60], str(e)[:60]); continue
            n += 1; fn = f"{name}_{n}.jpg"; ImageOps.fit(im, (1920, 1080), centering=(0.5, 0.4)).save(os.path.join(out, fn), quality=86); cred[fn] = at; time.sleep(1.5)
            if n >= N: break
    except Exception as e: print("query failed", q, str(e)[:80])
    print(name, n, flush=True); time.sleep(4)   # Commons rate limit
json.dump(cred, open(os.path.join(out, "credits.json"), "w"), indent=1, ensure_ascii=False)
fs = sorted(cred); W, H, C = 400, 225, 6; sheet = Image.new("RGB", (W * C, H * (-(-len(fs) // C) or 1)))
for i, f in enumerate(fs):
    im = Image.open(os.path.join(out, f)).resize((W, H)); ImageDraw.Draw(im).text((6, 6), f, fill="yellow", stroke_width=2, stroke_fill="black"); sheet.paste(im, (i % C * W, i // C * H))
sheet.save(os.path.join(out, "sheet.jpg"), quality=85)
