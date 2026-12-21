#!/usr/bin/env python3
"""Run a list of generation jobs on Poyo (api.poyo.ai) and download the results.

    python3 studio/tools/poyo_run.py JOBS.json OUT_DIR [--ledger LEDGER.csv] [--only NAME ...]

JOBS.json is a list of {"label": "C1-flatlay", "body": {"model": "...", "input": {...}}}. Jobs are submitted,
polled (Poyo allows one status call per task every 2 s), downloaded with curl (the CDN refuses Python's
user agent) to OUT_DIR/<label>.<ext>, and recorded in OUT_DIR/results.json and the project ledger at
0.005 USD per credit. The session proxy injects the API key; no key is read here.

Probing a model's parameters: Poyo validates known fields but silently ignores unknown ones, so a probe with a
valid prompt can be accepted and billed. Probe with an empty or too-short prompt only.

Prices seen (credits): kling-4.0-image 2K 14, seedream-5.5 2K 7, nano-banana-pro 18, magi-2 64 per 4 s.
"""
import argparse, csv, json, os, subprocess, sys, time, urllib.request

API = "https://api.poyo.ai/api"
_ENV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")   # studio/.env (git-ignored) holds local keys
if os.path.exists(_ENV):
    for _l in open(_ENV, encoding="utf-8"):
        _k, _s, _v = _l.strip().partition("=")
        if _s and _k and not _k.startswith("#") and _v.strip():
            os.environ.setdefault(_k.strip(), _v.strip().strip("\"'"))
H = {"Authorization": "Bearer " + os.environ.get("POYO_API_KEY", "proxy-injected"), "Content-Type": "application/json"}  # POYO_API_KEY locally
USD_PER_CREDIT = 0.005


def call(path, body=None):
    req = urllib.request.Request(API + path, headers=H, data=json.dumps(body).encode() if body else None,
                                 method="POST" if body else "GET")
    for attempt in range(6):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code == 429:
                time.sleep(3); continue
            raise SystemExit(f"{path}: HTTP {e.code} {msg}")
        except OSError:
            time.sleep(2 * (attempt + 1))
    raise SystemExit(f"{path}: gave up")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jobs"); ap.add_argument("out")
    ap.add_argument("--ledger"); ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    jobs = [j for j in json.load(open(a.jobs)) if not a.only or j["label"] in a.only]
    os.makedirs(a.out, exist_ok=True)
    rpath = os.path.join(a.out, "results.json")
    results = json.load(open(rpath)) if os.path.exists(rpath) else {}
    tasks = {}
    for j in jobs:
        r = call("/generate/submit", j["body"])
        if r.get("code") != 200:
            print("REFUSED", j["label"], r, flush=True); continue
        tasks[j["label"]] = (r["data"]["task_id"], j["body"]["model"], time.time())
        print("submitted", j["label"], r["data"]["task_id"], flush=True)
    while tasks:
        time.sleep(8)
        for lab, (tid, model, t0) in list(tasks.items()):
            d = call(f"/generate/status/{tid}").get("data") or {}
            time.sleep(2.1)
            if d.get("status") not in ("finished", "failed"):
                continue
            del tasks[lab]
            e = {"task": tid, "model": model, "status": d["status"], "credits": d.get("credits_amount"),
                 "seconds": round(time.time() - t0)}
            files = d.get("files") or []
            if files:
                url = files[0]["file_url"]
                path = os.path.join(a.out, lab + os.path.splitext(url)[1])
                subprocess.run(["curl", "-sf", "-o", path, url], check=True)
                e.update(url=url, file=path)
            else:
                e["error"] = d.get("error") or d
            results[lab] = e
            json.dump(results, open(rpath, "w"), indent=1)
            print(d["status"], lab, e.get("credits"), "credits", flush=True)
            if a.ledger:
                new = not os.path.exists(a.ledger)
                with open(a.ledger, "a", newline="") as f:
                    w = csv.writer(f)
                    if new:
                        w.writerow(["label", "task", "model", "state", "credits", "usd", "seconds"])
                    c = e.get("credits") or 0
                    w.writerow([lab, tid, "poyo:" + model, d["status"], c, round(c * USD_PER_CREDIT, 4), e["seconds"]])
    print("balance", call("/user/balance")["data"]["credits_amount"])


if __name__ == "__main__":
    sys.exit(main())
