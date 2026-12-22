#!/usr/bin/env python3
"""Higgsfield Soul 2.0 stills through the user's own API key (api.higgsfield.ai).
The key comes from studio/.env (HF_KEY) on a local machine; in the Claude cloud session the proxy adds it.

  python3 studio/tools/higgs_soul.py JOBS.json OUT_DIR [--ledger LEDGER.csv]

JOBS.json: [{"label": "s1", "body": {"prompt": "...", "aspect_ratio": "9:16", "resolution": "1080p", "batch_size": 1}}]
Soul 2.0 only. Jobs run in parallel and are submitted once: a failed or unclear job is reported, never resubmitted.
Finished requests can be fetched again for free: GET /requests/<id>/status.
"""
import csv, json, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
API = "https://api.higgsfield.ai"
MODEL = "higgsfield-ai/soul/v2/standard"
PRICE = {"720p": .0032, "1080p": .0057}  # listed on open.higgsfield.ai, Dec 2026

_ENV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")   # studio/.env (git-ignored) holds local keys
if os.path.exists(_ENV):
    for _l in open(_ENV, encoding="utf-8-sig"):
        _k, _s, _v = _l.strip().partition("=")
        if _s and _k and not _k.startswith("#") and _v.strip(): os.environ.setdefault(_k.strip(), _v.strip().strip("\"'"))
_E = os.environ.get
KEY = _E("HF_KEY") or ":".join(x for x in (_E("HF_API_KEY") or _E("HF_API_KEY_ID"), _E("HF_API_SECRET") or _E("HF_API_KEY_SECRET")) if x)
HDR = {"Content-Type": "application/json", "User-Agent": "studio-tools", **({"Authorization": "Key " + KEY} if KEY else {})}

def call(method, path, body=None):
    r = urllib.request.Request(API + path, json.dumps(body).encode() if body is not None else None, HDR, method=method)
    with urllib.request.urlopen(r, timeout=60) as f: return json.load(f)

def run(job, out):
    label, body, t0 = job["label"], job["body"], time.time()
    try: rid = call("POST", "/" + MODEL, body)["request_id"]
    except urllib.error.HTTPError as e: return [label, "", f"refused {e.code}: {e.read().decode()[:400]}", 0, ""]
    except Exception as e: return [label, "", f"unclear, check the account before resending: {e}", 0, ""]
    print(label, "submitted", rid, flush=True)
    while time.time() - t0 < 300:
        time.sleep(3)
        try: s = call("GET", f"/requests/{rid}/status")
        except Exception: continue
        if s.get("status") in ("completed", "failed", "nsfw", "canceled", "cancelled"): break
    else: return [label, rid, "still running", 0, ""]
    if s["status"] != "completed": return [label, rid, s["status"], 0, json.dumps(s)[:300]]
    files = []
    for i, im in enumerate(s["images"]):
        p = os.path.join(out, label + (f"_{i+1}" if len(s["images"]) > 1 else "") + ".png")
        try:
            with urllib.request.urlopen(im["url"], timeout=60) as f, open(p, "wb") as g: g.write(f.read())
            files.append(p)
        except Exception as e: files.append(f"{im['url']} ({e})")
    return [label, rid, "done", PRICE.get(body.get("resolution", "720p"), 0) * len(files), " ".join(files)]

if __name__ == "__main__":
    jobs, out = json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]; os.makedirs(out, exist_ok=True)
    with ThreadPoolExecutor(4) as ex: rows = list(ex.map(lambda j: run(j, out), jobs))
    for r in rows: print(r)
    if "--ledger" in sys.argv:
        with open(sys.argv[sys.argv.index("--ledger") + 1], "a", newline="", encoding="utf-8") as f:
            for l, rid, st, c, p in rows: csv.writer(f).writerow([l, "higgsfield_api", "soul_2", st, round(c, 4), "", f"{p} ({rid})"])
