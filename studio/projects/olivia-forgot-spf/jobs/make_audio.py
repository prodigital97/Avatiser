"""Original music and sound effects, Seed Audio 1.5 ($0.002 per second). Usage: python3 make_audio.py OUT_DIR [name ...]"""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../tools")); import argo_run as A
J = {"music": "Original 13-second instrumental for a short comic suspense film about someone forgetting something. No vocals, no speech, no sound effects. "
  "0 to 5.8 seconds: a tense, stylish ticking groove at exactly 96 BPM, dry clock-like percussion, plucked low double bass, muted strings slowly rising, playful heist mood. "
  "At 5.8 seconds everything stops dead: complete silence until 7.5 seconds. At 7.5 seconds the groove slams back louder and faster with hand claps and a bold bass line, and at 9.5 seconds lands on one big warm major chord with a bright bell that rings out and fades cleanly by 12.5 seconds.",
 "sfx": "A sheet of clean, dry, close film sound effects, each separated by one full second of complete silence, no music, no voices, in this order: "
  "1. five brisk high-heel steps on a wooden floor, walking away. 2. a solid wooden door closing with a metal latch click. 3. a soft lift arrival chime, then steel lift doors sliding open. 4. a heavy wooden door thrown open hard, handle hitting the wall. 5. six fast running heel steps on wood coming closer. 6. a quick hand snatch of a small plastic tube off a stone counter with a short cloth whoosh."}
def go(k):
    s, raw = A.req("POST", "https://argolink.io/api/v3/contents/generations", json.dumps({"model": "seed-audio-1.5", "output_format": "wav", "content": [{"type": "text", "text": J[k]}]}).encode(), {"Content-Type": "application/json"}, 300)
    try: d = json.loads(raw); u = d["content"]["audios"][0]["url"]
    except Exception: return k, s, raw[:300]
    open(f"{sys.argv[1]}/{k}.wav", "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "curl/8.5.0"}), timeout=60).read()); return k, s, d["usage"], u
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(go, sys.argv[2:] or J): print(*r)
