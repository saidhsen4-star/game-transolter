import json, re, sys, time, ssl, urllib.parse, urllib.request, urllib.error, threading

sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

T = r"C:\Users\parja\AppData\Local\Temp\opencode"
IN = T + r"\locres_ckb.json"
OUT = T + r"\locres_ckb_fixed.json"

tagre = re.compile(r"<[^<>]*>")

ctx = ssl._create_unverified_context()
HOSTS = [
    "https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=ar&tl=ckb&",
    "https://clients4.google.com/translate_a/t?client=dict-chrome-ex&sl=ar&tl=ckb&",
    "https://clients2.google.com/translate_a/t?client=dict-chrome-ex&sl=ar&tl=ckb&",
    "https://clients1.google.com/translate_a/t?client=dict-chrome-ex&sl=ar&tl=ckb&",
    "https://translate.google.com/translate_a/t?client=gtx&sl=ar&tl=ckb&",
    "https://translate.googleapis.com/translate_a/t?client=gtx&sl=ar&tl=ckb&",
]
host_until = {h: 0.0 for h in HOSTS}
host_lock = threading.Lock()


def http_get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        return r.read().decode("utf-8", "replace")


def tostr(x):
    if isinstance(x, str):
        return x
    if isinstance(x, list):
        return "".join(tostr(y) for y in x)
    if isinstance(x, dict):
        for k in ("trans", "translation", "text", "sentences"):
            if k in x:
                return tostr(x[k])
    return ""


def translate_batch(texts):
    q = "&".join("q=" + urllib.parse.quote(t, safe="") for t in texts)
    last = None
    deadline = time.time() + 240
    while time.time() < deadline:
        with host_lock:
            now = time.time()
            avail = [h for h in HOSTS if host_until[h] <= now]
        if not avail:
            time.sleep(0.5)
            continue
        h = avail[int(time.time() * 1000) % len(avail)]
        try:
            body = http_get(h + q)
            obj = json.loads(body)
            if isinstance(obj, list) and len(obj) == len(texts):
                return [tostr(x) for x in obj]
            if isinstance(obj, list) and len(texts) == 1:
                return [tostr(obj)]
            last = "bad shape: " + body[:120]
            with host_lock:
                host_until[h] = time.time() + 2
        except urllib.error.HTTPError as e:
            last = "HTTP %s" % e.code
            with host_lock:
                host_until[h] = time.time() + (45 if e.code in (429, 503) else 4)
        except Exception as e:
            last = repr(e)
            with host_lock:
                host_until[h] = time.time() + 4
        time.sleep(0.12)
    raise RuntimeError("batch failed: " + str(last))


data = json.load(open(IN, encoding="utf-8"))

# 1) positional tag restoration for equal tag counts
fixed = 0
mismatch = []
for e in data:
    src = e.get("value", "")
    dst = e.get("value_ckb", "")
    if not src.strip():
        continue
    a = tagre.findall(src)
    b = tagre.findall(dst)
    if len(a) == len(b):
        if a != b:
            out = []
            i = 0
            for part in re.split(r"(<[^<>]*>)", dst):
                if part.startswith("<") and part.endswith(">"):
                    out.append(a[i])
                    i += 1
                else:
                    out.append(part)
            e["value_ckb"] = "".join(out)
            fixed += 1
    else:
        mismatch.append(e)

print("positional tag fixes:", fixed)
print("mismatch entries:", len(mismatch))

# 2) rebuild mismatch entries by translating only text segments
jobs = []          # (entry, [segment indices])
seg_texts = []
for e in mismatch:
    parts = re.split(r"(<[^<>]*>)", e["value"])
    idxs = []
    for i, p in enumerate(parts):
        if p.startswith("<") and p.endswith(">") and tagre.fullmatch(p):
            continue
        if p.strip():
            idxs.append(i)
            seg_texts.append(p)
    jobs.append((e, parts, idxs))

print("segments to translate:", len(seg_texts))
res = {}
B = 40
for i in range(0, len(seg_texts), B):
    chunk = seg_texts[i:i + B]
    try:
        out = translate_batch(chunk)
    except Exception as ex:
        print("chunk failed", i, ex)
        out = chunk  # fallback keep source
    for k, v in zip(range(i, i + len(chunk)), out):
        res[k] = v
    print("translated segments", min(i + B, len(seg_texts)), "/", len(seg_texts))

pos = 0
for e, parts, idxs in jobs:
    newparts = list(parts)
    for i in idxs:
        newparts[i] = res.get(pos, parts[i])
        pos += 1
    e["value_ckb"] = "".join(newparts)

# 3) fill missing translations (empty value_ckb)
missing = [e for e in data if e.get("value", "").strip() and not e.get("value_ckb", "").strip()]
print("missing after fix:", len(missing))
if missing:
    texts = [e["value"] for e in missing]
    out = translate_batch(texts)
    for e, v in zip(missing, out):
        e["value_ckb"] = v

json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT)

# verify
bad = 0
for e in data:
    src = e.get("value", "")
    dst = e.get("value_ckb", "")
    if not src.strip():
        continue
    if tagre.findall(src) != tagre.findall(dst):
        bad += 1
        if bad <= 5:
            print("STILL BAD", e["key"])
            print("  ", tagre.findall(src)[:8])
            print("  ", tagre.findall(dst)[:8])
print("entries with tag mismatch after fix:", bad)
