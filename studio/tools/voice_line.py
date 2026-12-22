"""Re-record one line in an approved voice (Seed Audio 1.5 on ArgoLink, $0.002 per second).

python3 studio/tools/voice_line.py REF.mp3 OUT_PREFIX "prompt 1" ["prompt 2" ...]
REF is a clean sample of the approved AI voice, without the word that needs fixing. Prompts call it @Audio 1."""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import argo_run as A
ref, out = sys.argv[1:3]; url = A.upload(ref, "muse-video-2")
def go(a):
    i, p = a

    s, raw = A.req("POST", "https://argolink.io/api/v3/contents/generations", json.dumps({"model": "seed-audio-1.5", "output_format": "wav", "content": [
        {"type": "text", "text": p}, {"type": "audio_url", "audio_url": {"url": url}, "role": "reference_audio"}]}).encode(), {"Content-Type": "application/json"}, 110)
    try: u = json.loads(raw)["content"]["audios"][0]["url"]
    except Exception: return i, s, raw[:300]
    open(f"{out}{i}.wav", "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "curl/8.5.0"}), timeout=60).read()); return i, s, json.loads(raw).get("usage")
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(go, enumerate(sys.argv[3:], 1)): print(*r)
