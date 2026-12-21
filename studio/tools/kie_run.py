#!/usr/bin/env python3
"""Run a list of generation jobs on Kie (api.kie.ai) and download the results.

    python3 studio/tools/kie_run.py JOBS.json OUT_DIR [--ledger LEDGER.csv] [--only NAME ...]

JOBS.json is a list of {"label": "...", "credits": 7, "body": {"model": "...", "input": {...}}}. Jobs are submitted
to /api/v1/jobs/createTask, polled at /api/v1/jobs/recordInfo, downloaded with curl to OUT_DIR/<label>.<ext>, and
logged to OUT_DIR/results.json and the ledger (credits as given in the job, 0.005 USD each; Kie does not return
the charge). The session proxy injects the API key. Balance is checked first and printed at the end.
Prices seen (credits): flux-2/pro-image-to-image 2K 7, seedream/5-5-image-to-image 2K 6.3 + 1.44 per ref.
"""
import argparse, csv, json, os, subprocess, sys, time, urllib.request

API = "https://api.kie.ai/api/v1"
_ENV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")   # studio/.env (git-ignored) holds local keys
if os.path.exists(_ENV):
    for _l in open(_ENV, encoding="utf-8"):
        _k, _s, _v = _l.strip().partition("=")
        if _s and _k and not _k.startswith("#") and _v.strip():
            os.environ.setdefault(_k.strip(), _v.strip().strip("\"'"))
H = {"Authorization": "Bearer " + os.environ.get("KIE_API_KEY", "proxy-injected"), "Content-Type": "application/json"}  # KIE_API_KEY locally


def call(path, body=None):
    req = urllib.request.Request(API + path, headers=H, data=json.dumps(body).encode() if body else None,
                                 method="POST" if body else "GET")
    for attempt in range(6):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except OSError:
            time.sleep(2 * (attempt + 1))
    raise SystemExit(f"{path}: gave up")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jobs"); ap.add_argument("out"); ap.add_argument("--ledger"); ap.add_argument("--only", nargs="*")
    ap.add_argument("--resume", nargs="*", metavar="LABEL=TASKID",
                    help="poll tasks already submitted (no new spend), e.g. after a crash")
    a = ap.parse_args()
    jobs = [j for j in json.load(open(a.jobs)) if not a.only or j["label"] in a.only]
    if a.resume:
        jobs = []
    need = sum(j.get("credits", 0) for j in jobs)
    bal = call("/chat/credit")["data"]
    print(f"balance {bal}, this run needs about {need}", flush=True)
    if need > bal and not a.resume:
        raise SystemExit("not enough Kie credits; nothing submitted")
    os.makedirs(a.out, exist_ok=True)
    rpath = os.path.join(a.out, "results.json")
    results = json.load(open(rpath)) if os.path.exists(rpath) else {}
    tasks = {}
    if a.resume:
        byl = {j["label"]: j for j in json.load(open(a.jobs))}
        for kv in a.resume:
            lab, tid = kv.split("=", 1)
            tasks[lab] = (tid, byl[lab], time.time())
        jobs = []
    for j in jobs:
        r = call("/jobs/createTask", j["body"])
        if r.get("code") != 200:
            print("REFUSED", j["label"], r, flush=True); continue
        tasks[j["label"]] = (r["data"]["taskId"], j, time.time())
        print("submitted", j["label"], r["data"]["taskId"], flush=True)
    while tasks:
        time.sleep(6)
        for lab, (tid, j, t0) in list(tasks.items()):
            d = call(f"/jobs/recordInfo?taskId={tid}").get("data") or {}
            if d.get("state") not in ("success", "fail"):
                continue
            del tasks[lab]
            e = {"task": tid, "model": j["body"]["model"], "state": d["state"], "seconds": round(time.time() - t0)}
            urls = json.loads(d.get("resultJson") or "{}").get("resultUrls") or []
            if urls:
                path = os.path.join(a.out, lab + os.path.splitext(urls[0].split("?")[0])[1])
                ok = subprocess.run(["curl", "-sf", "--retry", "5", "--retry-all-errors", "--retry-delay", "3",
                                     "-o", path, urls[0]]).returncode == 0
                e.update(url=urls[0], file=path if ok else None)
                if not ok:
                    print("DOWNLOAD FAILED (url kept in results.json)", lab, flush=True)
            else:
                e["error"] = d.get("failMsg") or d
            results[lab] = e
            json.dump(results, open(rpath, "w"), indent=1)
            print(d["state"], lab, flush=True)
            if a.ledger:
                c = j.get("credits", 0) if d["state"] == "success" else 0
                with open(a.ledger, "a", newline="") as f:
                    csv.writer(f).writerow([lab, tid, "kie:" + j["body"]["model"], d["state"], c, round(c * 0.005, 4), e["seconds"]])
    print("balance", call("/chat/credit")["data"])


if __name__ == "__main__":
    sys.exit(main())
