import json, sys, time, ssl, urllib.parse, urllib.request, urllib.error, os, threading, queue, re

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
except Exception:
    pass

T = r"C:\Users\parja\AppData\Local\Temp\opencode"
IN = os.path.join(T, "locres_ar.json")
OUT = os.path.join(T, "locres_ckb.json")
CSV = os.path.join(T, "translation_review.csv")
STATE = os.path.join(T, "locres_ckb.json.progress.json")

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
            time.sleep(1.0)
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


entries = json.load(open(IN, encoding="utf-8"))


def keyof(s):
    return s.replace("\u200e", "").replace("\u200f", "")


uniq = {}
order = []
for e in entries:
    v = e.get("value", "")
    if not v or not v.strip():
        continue
    k = keyof(v)
    if k not in uniq:
        uniq[k] = None
        order.append(k)

done = {}
if os.path.exists(STATE):
    try:
        done = json.load(open(STATE, encoding="utf-8"))
    except Exception:
        done = {}

pending = [k for k in order if k not in done or not done.get(k)]
print("total unique:", len(order), "done:", len(done), "pending:", len(pending), flush=True)

MAX_LEN = 4800
batches = []
cur, cur_len = [], 0
for k in pending:
    L = len(urllib.parse.quote(k, safe="")) + 3
    if L > MAX_LEN:
        if cur:
            batches.append(cur); cur, cur_len = [], 0
        batches.append([k])          # sent alone
        continue
    if cur and (cur_len + L > MAX_LEN or len(cur) >= 40):
        batches.append(cur); cur, cur_len = [], 0
    cur.append(k); cur_len += L
if cur:
    batches.append(cur)
print("batches:", len(batches), flush=True)

qbatches = queue.Queue()
for b in batches:
    qbatches.put(b)

state_lock = threading.Lock()
save_lock = threading.Lock()
counters = {"ok": 0, "fail": 0, "strs": 0}
t0 = time.time()
last_save = [0.0]


def save():
    with save_lock:
        tmp = STATE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(done, f, ensure_ascii=False)
        os.replace(tmp, STATE)


def worker(wid):
    while True:
        try:
            batch = qbatches.get_nowait()
        except queue.Empty:
            return
        try:
            res = translate_batch(batch)
            if len(res) != len(batch):
                raise RuntimeError("count mismatch %d/%d" % (len(res), len(batch)))
        except Exception as e:
            # split and retry smaller
            if len(batch) > 1:
                mid = len(batch) // 2
                qbatches.put(batch[:mid])
                qbatches.put(batch[mid:])
                continue
            with state_lock:
                counters["fail"] += 1
                done[batch[0]] = batch[0]
            continue
        with state_lock:
            for k, v in zip(batch, res):
                done[k] = v
            counters["ok"] += 1
            counters["strs"] += len(batch)
            now = time.time()
            if now - last_save[0] > 5:
                last_save[0] = now
                save()
                el = now - t0
                rate = counters["strs"] / el if el > 0 else 0
                left = len(pending) - counters["strs"]
                eta = left / rate if rate > 0 else 0
                print("ok=%d fail=%d strs=%d %.1f/s eta=%.0fm" % (counters["ok"], counters["fail"], counters["strs"], rate, eta / 60), flush=True)
        time.sleep(0.05)


threads = [threading.Thread(target=worker, args=(i,), daemon=True) for i in range(8)]
for th in threads:
    th.start()
for th in threads:
    th.join()

save()
print("done. ok=%d fail=%d strs=%d elapsed=%.0fs" % (counters["ok"], counters["fail"], counters["strs"], time.time() - t0), flush=True)

# ---- finalize: locres_ckb.json + CSV ----
out = []
for e in entries:
    ne = dict(e)
    v = e.get("value", "")
    if v and v.strip():
        ne["value_ckb"] = done.get(keyof(v), v)
    else:
        ne["value_ckb"] = v
    out.append(ne)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("wrote", OUT, flush=True)

import csv
with open(CSV, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["namespace", "key", "arabic", "kurdish"])
    for e in out:
        w.writerow([e["namespace"], e["key"], e.get("value", ""), e.get("value_ckb", "")])
print("wrote", CSV, flush=True)
