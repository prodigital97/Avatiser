#!/usr/bin/env python3
"""Build the prompt-breakdown PDF (stills and clips with their prompts, word for word) from the job files actually run.

  python3 -I breakdown.py STILLS_DIR STILL_JOBS.json[,MORE.json] CLIP_JOBS.json OUT.pdf
STILLS_DIR holds the approved stills by label (S01.png ...). Prompts are read from the job files, never retyped.
"""
import base64, html, io, json, os, subprocess, sys, tempfile
from PIL import Image

S, sj, kj, OUT = sys.argv[1:5]
still_jobs = [j for p in sj.split(",") for j in json.load(open(p))]
clip_jobs = json.load(open(kj))
TITLES = {"S01": "The hero", "S02-hidden": "Hidden in the chamomile", "S03-label-macro": "Label macro",
          "S04-cap-macro": "Cap macro", "S05-oil-petal": "Oil on the petal", "S06-cream-knife": "The knife",
          "S07-sunbeam-petals": "Petals in the beam", "S08-tilt-float": "Dutch-tilt float",
          "S08b-oil-on-tube": "Oil on the tube", "S09-bee": "The bee", "S10-squeeze": "The squeeze",
          "S11-hold": "The hold", "S12-skin": "The blend"}


def thumb(label, w=520):
    im = Image.open(os.path.join(S, label + ".png")).convert("RGB")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def name(path):
    return os.path.basename(path).rsplit(".", 1)[0]


def refs(files):
    out = []
    for k, f in enumerate(files, 1):
        n = name(f)
        out.append(f"img{k} = " + ("product photo" if n == "pack" else f"still {n.split('-')[0]}"))
    return " · ".join(out)


cards = []
seen = set()
for j in still_jobs:
    lab = "S01" if j["label"].startswith("S01") else j["label"]
    if lab in seen or not os.path.exists(os.path.join(S, lab + ".png")):
        continue
    seen.add(lab)
    b = j["body"]
    cards.append(f"""<section class="card"><img src="{thumb(lab)}"><div><p class="k">STILL {lab.split('-')[0][1:]}</p>
<h2>{TITLES.get(lab, lab)}</h2><p class="meta">Nano Banana Pro · {b['aspect_ratio']} · {b['resolution']} · {refs(b['files'])}</p>
<p class="p">{html.escape(b['prompt'])}</p></div></section>""")
for j in clip_jobs:
    b = j["body"]
    st, en = name(b["start_image"]["file"]), (name(b["end_image"]["file"]) if b.get("end_image") else None)
    imgs = f'<img src="{thumb(st, 300)}">' + (f'<img src="{thumb(en, 300)}">' if en else "")
    lab = j["label"]
    cards.append(f"""<section class="card clip"><div class="pair">{imgs}</div><div><p class="k">CLIP {lab[1:3]}</p>
<h2>{lab[4:].replace('-', ' ').capitalize()}</h2><p class="meta">Kling 3.0 · {b['duration']} s · {b['resolution']} ·
start {st}{' · end ' + en if en else ''}</p><p class="p">{html.escape(b['prompt'])}</p></div></section>""")

doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 14mm; }}
body {{ font-family: Inter, sans-serif; color: #2a2522; background: #f4efe9; margin: 0; }}
.cover {{ height: 255mm; display: flex; flex-direction: column; justify-content: flex-end; page-break-after: always; }}
.cover img {{ width: 100%; height: 150mm; object-fit: cover; border-radius: 6px; }}
.cover h1 {{ font-weight: 300; font-size: 40pt; margin: 10mm 0 2mm; }}
.k {{ font: 8pt monospace; letter-spacing: .12em; color: #8a7f76; margin: 0; }}
.card {{ display: flex; gap: 8mm; padding: 6mm 0; border-bottom: 1px solid #ddd3c9; page-break-inside: avoid; }}
.card > img {{ width: 62mm; border-radius: 4px; align-self: flex-start; }}
.pair {{ display: flex; gap: 2mm; width: 62mm; flex: none; }} .pair img {{ width: 30mm; border-radius: 4px; }}
h2 {{ font-weight: 400; font-size: 17pt; margin: 1mm 0 1mm; }}
.meta {{ font-size: 8pt; color: #8a7f76; margin: 0 0 2mm; }} .p {{ font-size: 8.6pt; line-height: 1.45; margin: 0; }}
</style></head><body>
<div class="cover"><img src="{thumb('S01', 1100)}"><p class="k">CONCEPT FILM · FULL PROMPT BREAKDOWN</p>
<h1>Olivia SPF 40, <i>Calm at Noon</i></h1>
<p class="meta">Stills: Nano Banana Pro · Clips: Kling 3.0 · Fourthwave Studio / Avatiser · Concept work; prompts reproduced
word for word from the job files. img1 = the hero still (S01), attached for set, light and colour.</p></div>
{''.join(cards)}</body></html>"""
src = os.path.join(tempfile.mkdtemp(), "breakdown.html")
open(src, "w").write(doc)
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
      "await p.goto('file://'+process.argv[1],{waitUntil:'load'});"
      "await p.pdf({path:process.argv[2],format:'A4',printBackground:true});await b.close();})();")
subprocess.run(["node", "-e", js, src, os.path.abspath(OUT)], check=True)  # Node Playwright is preinstalled
print("ok", OUT, len(cards), "cards")
