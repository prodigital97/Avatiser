#!/usr/bin/env python3
"""Run image and video jobs on ArgoLink (argolink.io). The session proxy injects the key.

  python3 studio/tools/argo_run.py JOBS.json OUT_DIR [--ledger studio/projects/<slug>/ledger.csv]
  python3 studio/tools/argo_run.py --balance
  python3 studio/tools/argo_run.py --upload FILE [--model magi-2]   # prints a media_url (free, 7 days)
  python3 studio/tools/argo_run.py JOBS.json --estimate [--only a,b]  # cost of the listed jobs, no spend

JOBS.json is a list of {"label": ..., "kind": "image"|"video", "body": {...}}.
- image: POST /v1/images/edits. body has model, prompt, aspect_ratio, resolution and
  "files": [local paths] (sent as multipart image[]) or "images": [{"image_url": ...}].
  Without files/images it goes to /v1/images/generations. Saves OUT_DIR/<label>.png.
- video: POST /v1/videos/generations with body as JSON. Any reference_images entry given as
  {"file": path} is uploaded first. Polls until done, saves OUT_DIR/<label>.mp4.
Pricing (Dec 2026): seedream-5.5 2K $0.0175 + $0.004 per reference; magi-2 $0.068 per second;
happywan $0.029/0.058/0.116 per second at 480p/720p/1080p, reference images and audio free, reference videos billed
by their length at the same rate (see studio/research/assets-to-video.md).
"""
import base64, csv, json, mimetypes, os, sys, time, urllib.request, urllib.error, uuid
from concurrent.futures import ThreadPoolExecutor

BASE = "https://argolink.io/v1"
# Key: ARGOLINK_API_KEY on a local machine; in the Claude cloud session the proxy injects it.
_ENV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")   # studio/.env (git-ignored) holds local keys
if os.path.exists(_ENV):
    for _l in open(_ENV, encoding="utf-8-sig"):
        _k, _s, _v = _l.strip().partition("=")
        if _s and _k and not _k.startswith("#") and _v.strip():
            os.environ.setdefault(_k.strip(), _v.strip().strip("\"'"))
HDR = {"Authorization": "Bearer " + os.environ.get("ARGOLINK_API_KEY", "proxy-injected"),
       "User-Agent": "curl/8.5.0"}  # the default Python agent is refused on some ArgoLink paths
PRICE = {"seedream-5.5": {"1k": 0.01, "2k": 0.0175, "ref": 0.004},
         "nano-banana-pro": {"1k": 0.03, "2k": 0.03, "4k": 0.03},
         "nano-banana-3": {"1k": 0.02, "2k": 0.02, "4k": 0.025},
         "nano-banana-2.1": {"1k": 0.02, "2k": 0.02, "4k": 0.025},
         "muse-image-2": {"1k": 0.004, "2k": 0.004},
         "magi-2": {"sec": 0.068},
         "muse-video-2": {"720p": 0.00756},
         "seedance-2.0-mini": {"480p": 0.0299, "720p": 0.0643},
         "seedance-2.5": {"480p": 0.0874, "720p": 0.196, "1080p": 0.483, "4k": 0.777},
         "pixverse-v7": {"480p": 0.0255, "720p": 0.0468, "1080p": 0.0899, "2k": 0.1638},
         "kling-3.0": {"720p": 0.1134, "1080p": 0.1512, "4k": 0.378},
         "kling-4.0": {"720p": 0.1256, "1080p": 0.188},
         "wan-3": {"480p": 0.029, "720p": 0.058, "1080p": 0.116},
         "happywan": {"480p": 0.029, "720p": 0.058, "1080p": 0.116},
         "happywan-prime": {"480p": 0.054054, "720p": 0.108108, "1080p": 0.216216}}


def estimate(job):
    """Expected USD for one job before it runs (video: per output second plus reference-video seconds, which you
    state as "seconds" on each reference_videos entry; images: per image plus references)."""
    b = job["body"]; p = PRICE.get(b.get("model"), {})
    if job["kind"] == "video":
        secs = b.get("duration", 5) + sum(e.get("seconds", 0) for e in b.get("reference_videos", []))
        return secs * p.get(b.get("resolution", "720p"), p.get("sec", 0))
    nref = len(b.get("files") or b.get("images") or [])
    return p.get(b.get("resolution", "2k"), 0) + nref * p.get("ref", 0)


def req(method, url, data=None, headers=None, timeout=600):
    h = dict(HDR, **(headers or {}))
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def jreq(method, path, body=None, timeout=600):
    data = json.dumps(body).encode() if body is not None else None
    s, b = req(method, BASE + path, data, {"Content-Type": "application/json"} if data else None, timeout)
    try:
        return s, json.loads(b)
    except Exception:
        return s, {"raw": b[:500].decode(errors="replace")}


def balance():
    return jreq("GET", "/account/balance")[1]


def upload(path, model="magi-2"):
    ct = mimetypes.guess_type(path)[0] or "image/png"
    kind = ct.split("/")[0]
    s, t = jreq("POST", "/media/uploads", {"model": model, "type": kind, "content_type": ct,
                                            "size_bytes": os.path.getsize(path)})
    if s >= 300 or "upload_url" not in t:
        raise RuntimeError(f"upload ticket failed {s}: {t}")
    r = urllib.request.Request(t["upload_url"], data=open(path, "rb").read(), method="PUT",
                               headers={"Content-Type": ct})
    with urllib.request.urlopen(r, timeout=300) as resp:
        if resp.status >= 300:
            raise RuntimeError(f"PUT failed {resp.status}")
    return t["media_url"]


def multipart(fields, files):
    bnd = uuid.uuid4().hex
    out = []
    for k, v in fields.items():
        out += [f"--{bnd}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()]
    for p in files:
        ct = mimetypes.guess_type(p)[0] or "application/octet-stream"
        out += [f"--{bnd}\r\nContent-Disposition: form-data; name=\"image[]\"; filename=\"{os.path.basename(p)}\"\r\n"
                f"Content-Type: {ct}\r\n\r\n".encode(), open(p, "rb").read(), b"\r\n"]
    out.append(f"--{bnd}--\r\n".encode())
    return b"".join(out), f"multipart/form-data; boundary={bnd}"


def run_image(job, out):
    b = dict(job["body"]); files = b.pop("files", None)
    t0 = time.time()
    if files:
        fields = {k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in b.items()}
        fields.setdefault("response_format", "b64_json")
        data, ct = multipart(fields, files)
        s, raw = req("POST", BASE + "/images/edits", data, {"Content-Type": ct}, 900)
        try: r = json.loads(raw)
        except Exception: r = {"raw": raw[:300].decode(errors="replace")}
        nref = len(files)
    else:
        b.setdefault("response_format", "b64_json")
        s, r = jreq("POST", "/images/edits" if b.get("images") else "/images/generations", b, 900)
        nref = len(b.get("images") or [])
    if s >= 300 or not r.get("data"):
        return job["label"], "failed", 0, f"{s} {str(r)[:300]}", time.time() - t0
    d = r["data"][0]
    path = os.path.join(out, job["label"] + ".png")
    if d.get("b64_json"):
        open(path, "wb").write(base64.b64decode(d["b64_json"]))
    else:
        urllib.request.urlretrieve(d["url"], path)
    p = PRICE.get(b.get("model"), {})
    usd = p.get(b.get("resolution", "2k"), 0) + nref * p.get("ref", 0)
    return job["label"], "done", usd, path, time.time() - t0


def run_video(job, out):
    b = json.loads(json.dumps(job["body"]))
    for key in ("reference_images", "reference_videos", "reference_audios"):
        for e in b.get(key, []):
            e.pop("seconds", None); e.pop("role", None)  # planning notes, not API fields
            if "file" in e:
                e["url"] = upload(e.pop("file"), b["model"])
    for key in ("start_image", "end_image"):  # first/last frame models (Kling): {"file": local} -> {"url": media_url}
        if isinstance(b.get(key), dict) and "file" in b[key]:
            b[key] = {"url": upload(b[key]["file"], b["model"])}
    t0 = time.time()
    s, r = jreq("POST", "/videos/generations", b)
    rid = r.get("request_id")
    if not rid:
        return job["label"], "failed", 0, f"{s} {str(r)[:300]}", 0
    print(f"  {job['label']}: submitted {rid}", flush=True)
    while True:
        time.sleep(10)
        s, st = jreq("GET", f"/videos/{rid}", timeout=60)
        if st.get("status") in ("done", "failed", "expired"):
            break
    if st["status"] != "done":
        return job["label"], st["status"], 0, f"{rid} {str(st)[:300]}", time.time() - t0
    path = os.path.join(out, job["label"] + ".mp4")
    s, raw = req("GET", f"{BASE}/videos/{rid}/content", timeout=600)
    open(path, "wb").write(raw)
    secs = (st.get("usage") or {}).get("billed_seconds") or b.get("duration", 5)
    p = PRICE.get(b["model"], {})
    rate = p.get(b.get("resolution", ""), p.get("sec", 0))
    return job["label"], "done", secs * rate, path + f" ({rid})", time.time() - t0


def main():
    a = sys.argv[1:]
    if "--balance" in a:
        print(json.dumps(balance())); return
    if "--upload" in a:
        f = a[a.index("--upload") + 1]; m = a[a.index("--model") + 1] if "--model" in a else "magi-2"
        print(upload(f, m)); return
    jobs = json.load(open(a[0], encoding="utf-8"))
    led = a[a.index("--ledger") + 1] if "--ledger" in a else None
    only = a[a.index("--only") + 1].split(",") if "--only" in a else None
    if only: jobs = [j for j in jobs if j["label"] in only]
    if "--estimate" in a:
        tot = 0
        for j in jobs:
            c = estimate(j); tot += c
            print(f"{j['label']}: {j['body']['model']} {j['body'].get('resolution', '')} "
                  f"{j['body'].get('duration', '')}s ${c:.4f}")
        print(f"total ${tot:.4f} · balance {balance().get('available')}"); return
    out = a[1]; os.makedirs(out, exist_ok=True)
    print("balance before:", balance().get("available"))
    def one(j):
        try:
            return (run_video if j["kind"] == "video" else run_image)(j, out)
        except Exception as e:  # a dropped connection must not lose the other jobs' results or the ledger
            return j["label"], "error", 0, f"{type(e).__name__}: {e} (may still have been billed; check balance)", 0
    # Large 4K image responses come back as base64 in one body; more than two at once has dropped the proxy tunnel.
    n = 2 if all(j["kind"] == "image" for j in jobs) else 5  # Kling allows 5 concurrent tasks per account
    with ThreadPoolExecutor(n) as ex:
        res = list(ex.map(one, jobs))
    for lab, st, usd, info, dt in res:
        print(f"{lab}: {st} ${usd:.4f} {int(dt)}s {info}")
        if led:
            new = not os.path.exists(led)
            with open(led, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if new: w.writerow(["label", "provider", "model", "status", "usd", "seconds", "info"])
                m = next(j["body"]["model"] for j in jobs if j["label"] == lab)
                w.writerow([lab, "argo", m, st, round(usd, 4), int(dt), info])
    print("balance after:", balance().get("available"))


if __name__ == "__main__":
    main()
