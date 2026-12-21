#!/usr/bin/env python3
"""Rebuild a project's working folder from its assets.json, on any machine.

Usage:
  python3 studio/tools/recover_assets.py studio/projects/<slug>/assets.json WORK_DIR [--poster POSTER.pdf|.jpg]

assets.json keys (all optional):
  "argo_videos": {"clips/m00_phone.mp4": "<ArgoLink video id>"}   re-downloaded from GET /v1/videos/{id}/content
  "urls":        {"soul/s00.png": "https://…"}                     Higgsfield CDN frames, brand-site images
  "repo_files":  {"audio/music_v2.m4a": "studio/projects/<slug>/audio/music_v2.m4a"}   copied from the repo
  "poster_crops": {"logos/bbd.png": [x0, y0, x1, y1]}             cut from the client's poster (1748x2480 px page)

ArgoLink needs ARGOLINK_API_KEY in the environment (the Claude cloud session injects it instead).
Existing files are kept, so the command can be re-run safely.
"""
import json, os, shutil, subprocess, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import argo_run  # noqa: E402  (shares the auth header and base URL)

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def fetch(url, dst):
    r = urllib.request.Request(url, headers={"User-Agent": "curl/8.5.0"})
    with urllib.request.urlopen(r, timeout=300) as resp, open(dst, "wb") as fh:
        shutil.copyfileobj(resp, fh)


def poster_page(poster, work):
    """Return a 1748x2480 RGB page image of the poster (PDF rendered with pdftoppm, or an image)."""
    from PIL import Image
    if poster.lower().endswith(".pdf"):
        os.makedirs(f"{work}/pdf", exist_ok=True)
        subprocess.run(["pdftoppm", "-r", "212", "-jpeg", "-f", "1", "-l", "1", "-singlefile", poster, f"{work}/pdf/p-000"], check=True)
        poster = f"{work}/pdf/p-000.jpg"
    im = Image.open(poster).convert("RGB")
    if im.size != (1748, 2480):
        im = im.resize((1748, 2480), Image.LANCZOS)
    os.makedirs(f"{work}/pdf", exist_ok=True)
    im.save(f"{work}/pdf/p-000.jpg", quality=95)
    return im


def main():
    a = sys.argv[1:]
    man, work = json.load(open(a[0])), a[1]
    poster = a[a.index("--poster") + 1] if "--poster" in a else None
    ok = miss = 0
    def dst(rel):
        p = os.path.join(work, rel); os.makedirs(os.path.dirname(p), exist_ok=True); return p
    for rel, vid in man.get("argo_videos", {}).items():
        p = dst(rel)
        if os.path.exists(p): ok += 1; continue
        s, raw = argo_run.req("GET", f"{argo_run.BASE}/videos/{vid}/content", timeout=600)
        if s == 200 and raw[:4] != b"{\"er":
            open(p, "wb").write(raw); ok += 1; print("video", rel)
        else:
            miss += 1; print("MISSING video", rel, vid, s, raw[:120])
    for rel, url in man.get("urls", {}).items():
        p = dst(rel)
        if os.path.exists(p): ok += 1; continue
        try: fetch(url, p); ok += 1; print("url", rel)
        except Exception as e: miss += 1; print("MISSING url", rel, url, e)
    for rel, src in man.get("repo_files", {}).items():
        p = dst(rel)
        shutil.copyfile(os.path.join(REPO, src), p); ok += 1; print("repo", rel)
    crops = man.get("poster_crops", {})
    if crops:
        if not poster and not os.path.exists(f"{work}/pdf/p-000.jpg"):
            print(f"SKIPPED {len(crops)} poster crops: pass --poster with the client's poster"); miss += len(crops)
        else:
            from PIL import Image
            page = poster_page(poster, work) if poster else Image.open(f"{work}/pdf/p-000.jpg").convert("RGB")
            for rel, box in crops.items():
                page.crop(tuple(box)).save(dst(rel)); ok += 1; print("crop", rel)
    print(f"done: {ok} ready, {miss} missing -> {work}")
    sys.exit(1 if miss else 0)


if __name__ == "__main__":
    main()
