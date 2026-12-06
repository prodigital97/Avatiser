#!/usr/bin/env python3
"""Gold, Suspended: the layout pass for the full Avatiser service package.

    python3 studio/projects/gold-suspended/layouts/build.py      # writes html/*.html and manifest.json
    node studio/projects/gold-suspended/layouts/render.js        # renders every page to ../renders/package/final/

Every word on these images is typed here, never drawn by a generator. Copy is the brand's own (skin-miracle.com)
with the anti-ageing / wrinkle / pigmentation / collagen claims left out under the claims guardrail. Lines marked
CONFIRM are usage directions the site doesn't publish for that SKU; the client signs them off before going live.
Marketplace images carry no prices (Amazon and Nykaa image rules); ads and retail do.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
R = "../../renders/"                       # html/ lives one level below layouts/
IMG = {
    "hero": R + "delivery/01-hero-morning-gold.jpg", "suspended": R + "delivery/02-suspended.jpg",
    "four": R + "delivery/03-four-steps.jpg", "upward": R + "delivery/04-upward.jpg", "glow": R + "delivery/05-glow.jpg",
    "hero916": R + "package/hero-916.png", "web": R + "package/fix-web-banner.png",
    "macser": R + "package/fix-mac-serum.png", "maccream": R + "package/mac-cream-fixed.png",
    "hand": R + "package/fix-scale-hand.png", "selfie": R + "package/fix-ugc-selfie.png",
    "apply": R + "package/ugc-apply.png", "shelf": R + "package/ugc-shelf.png", "gift": R + "package/gift.png",
    "c_gel": R + "package/cut/gel.png", "c_toner": R + "package/cut/toner.png", "c_serum": R + "package/cut/serum.png",
    "c_cream": R + "package/cut/cream.png", "c_kit": R + "package/cut/kit.png",
    "main_serum": R + "package/pdp/serum-main.jpg", "main_gel": R + "package/pdp/gel-main.jpg",
    "main_toner": R + "package/pdp/toner-main.jpg", "main_cream": R + "package/pdp/cream-main.jpg",
    "main_kit": R + "package/pdp/kit-main.jpg",
}

# ---- copy (brand's words; guardrailed) ---------------------------------------------------------------------
SKU = {
    "gel": {"name": "Pure Gold Cleansing Gel", "size": "50 ml", "step": "Cleanse", "n": "01",
            "line": "Cleanses skin pores, eliminates dirt and grease whilst refreshing the face.",
            "head": "Cleanses.<br>Refreshes.", "chips": ["50 ml", "Clear gel with gold flakes", "Formulated in France"],
            "how": ["Wet your face and massage a little gel over the skin.", "Rinse well and pat dry.",
                    "Follow with Pure Gold Toner."], "how_confirm": True, "life": "suspended", "lifepos": "50% 40%"},
    "toner": {"name": "Pure Gold Toner", "size": "50 ml", "step": "Tone", "n": "02",
              "line": "Ensures a balance in skin moisture.",
              "head": "Balanced<br>moisture.", "chips": ["50 ml", "Gold flakes in every drop", "Formulated in France"],
              "how": ["After cleansing, pat toner over face and neck.", "Let it settle into the skin.",
                      "Follow with Pure Gold Serum."], "how_confirm": True, "life": "suspended", "lifepos": "50% 40%"},
    "serum": {"name": "Pure Gold Serum", "size": "30 ml", "step": "Treat", "n": "03",
              "line": "Keeps skin hydrated, making it soft and smooth.",
              "head": "Hydrated.<br>Soft.<br>Smooth.", "chips": ["30 ml", "Clear gel with gold flakes", "Formulated in France"],
              "how": ["Cleanse with the Pure Gold Cleansing Gel and tone with the Pure Gold Toner.",
                      "Press a few drops of serum onto face and neck.",
                      "Follow with Pure Gold Day Cream, and sunscreen in the daytime."],
              "how_confirm": True, "life": "hero", "lifepos": "50% 28%"},
    "cream": {"name": "Pure Gold Day Cream", "size": "20 g", "step": "Moisturise", "n": "04",
              "line": "Nourishes and moisturises skin, feeding moisture with its balanced pH.",
              "head": "Nourishes &amp;<br>moisturises.", "chips": ["20 g", "Rich, cushiony cream", "Formulated in France"],
              "how": ["Cleanse and tone.", "Apply a small amount to face and neck and massage gently upward.",
                      "Use every morning; follow with sunscreen in the daytime."],
              "how_confirm": False, "life": "upward", "lifepos": "50% 30%"},
}
ORDER = ["gel", "toner", "serum", "cream"]
KIT_LINE = "A 4-step ritual with gold-infused formulas to deliver an opulent glow."
SCALE_H = {"gel": 14.5, "toner": 14.5, "serum": 11.0, "cream": 3.5}       # cm, for true-scale ritual rows

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Marcellus&family=Inter:wght@400;500;600&display=block');
:root{--ivory:#F7F2E8;--paper:#FBF8F2;--ink:#2A2119;--ink2:#5B4E42;--gold:#9C7A2E;--gold2:#C9A85A;--line:rgba(42,33,25,.16)}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:var(--w);height:var(--h);overflow:hidden;background:var(--ivory);color:var(--ink);
  font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}
.f{position:relative;width:var(--w);height:var(--h);overflow:hidden}
.bg{position:absolute;inset:0;background-size:cover;background-repeat:no-repeat}
.d{font-family:Marcellus,serif;font-weight:400;letter-spacing:.01em;line-height:1.02}
.eyebrow{font:600 var(--eb,13px)/1 Inter;letter-spacing:.28em;text-transform:uppercase;color:var(--gold)}
.brand{font-family:Marcellus,serif;letter-spacing:.32em;text-transform:uppercase;color:var(--ink)}
.chip{display:inline-block;border:1px solid var(--line);border-radius:999px;background:rgba(251,248,242,.85);
  padding:.55em 1.1em;font-weight:500;color:var(--ink)}
.btn{display:inline-block;background:var(--ink);color:var(--paper);border-radius:999px;padding:.8em 1.6em;
  font-weight:600;letter-spacing:.04em}
.rule{height:1px;background:var(--gold2);opacity:.7}
.abs{position:absolute}
.cut{position:absolute;bottom:0;left:50%;transform:translateX(-50%);filter:drop-shadow(0 14px 18px rgba(60,40,10,.16))}
"""


def page(w, h, body, extra=""):
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}:root{{--w:{w}px;--h:{h}px}}{extra}"
            f"</style></head><body><div class='f'>{body}</div></body></html>")


def bg(key, pos="50% 50%", extra=""):
    return f"<div class='bg' style=\"background-image:url('{IMG[key]}');background-position:{pos};{extra}\"></div>"


def scrim(direction, stop1, stop2, color="247,242,232", mid=30, end=52):
    return (f"<div class='bg' style='background:linear-gradient({direction},rgba({color},{stop1}) 0%,"
            f"rgba({color},{stop2}) {mid}%,rgba({color},0) {end}%)'></div>")


PAGES = []   # (name, group, w, h, scale, html)


def add(name, group, w, h, scale, body, extra=""):
    PAGES.append((name, group, w, h, scale, page(w, h, body, extra)))


def ritual_row(width, height, highlight=None, label=True, unit=None, fs=1.0):
    """Four packs at true relative scale on a shared baseline, with step labels."""
    unit = unit or height * 0.62 / 14.5          # px per cm
    col = width / 4
    out = []
    for i, k in enumerate(ORDER):
        s = SKU[k]
        hpx = SCALE_H[k] * unit
        hi = highlight == k
        dim = "" if (highlight is None or hi) else "opacity:.42;"
        card = (f"<div class='abs' style='left:{i*col+col*0.06}px;top:0;width:{col*0.88}px;height:{height}px;"
                f"background:var(--paper);border:1px solid var(--gold2);border-radius:{18*fs}px'></div>") if hi else ""
        lab = (f"<div class='abs' style='left:{i*col}px;width:{col}px;top:{height*0.72}px;text-align:center;{dim}'>"
               f"<div class='eyebrow' style='--eb:{12*fs}px'>{s['n']} &nbsp;{s['step']}</div>"
               f"<div class='d' style='font-size:{21*fs}px;margin-top:{10*fs}px'>{s['name'].replace('Pure Gold ', 'Pure Gold<br>')}</div>"
               f"</div>") if label else ""
        out.append(card + f"<div class='abs' style='left:{i*col}px;width:{col}px;top:0;height:{height*0.66}px;{dim}'>"
                   f"<img class='cut' src='{IMG['c_' + k]}' style='height:{hpx}px'></div>" + lab)
    return f"<div class='abs' style='left:0;top:0;width:{width}px;height:{height}px'>{''.join(out)}</div>"


# =========================== A. MARKETPLACE (1000 css px @2 = 2000x2000) =================================
def pdp(name, body, extra=""):
    add(name, "Marketplace listing (Amazon / Nykaa / Flipkart, 2000×2000)", 1000, 1000, 2, body, extra)


for k in ORDER:
    s = SKU[k]
    # 02 benefits
    if k == "serum":
        pdp(f"pdp-{k}-02-benefits", bg("hand", "52% 50%", "left:440px") +
            "<div class='abs' style='left:0;top:0;width:440px;height:1000px;background:var(--paper)'></div>" +
            f"<div class='abs' style='left:60px;top:96px;width:340px'><div class='eyebrow'>{s['name']}</div>"
            f"<div class='d' style='font-size:72px;margin-top:26px'>{s['head']}</div>"
            f"<p style='font-size:22px;line-height:1.45;color:var(--ink2);margin-top:30px'>{s['line']}</p></div>"
            f"<div class='abs' style='left:64px;bottom:70px;display:flex;flex-direction:column;gap:12px;font-size:17px'>"
            + "".join(f"<span class='chip'>{c}</span>" for c in s["chips"]) + "</div>")
    elif k == "cream":
        pdp(f"pdp-{k}-02-benefits", bg("maccream", "50% 50%") + scrim("180deg", .95, .55) +
            f"<div class='abs' style='left:0;right:0;top:70px;text-align:center'><div class='eyebrow'>{s['name']}</div>"
            f"<div class='d' style='font-size:76px;margin-top:22px'>{s['head']}</div>"
            f"<p style='font-size:21px;line-height:1.45;color:var(--ink2);margin:22px auto 0;width:620px'>{s['line']}</p></div>"
            f"<div class='abs' style='left:0;right:0;bottom:56px;display:flex;justify-content:center;gap:12px;font-size:16px'>"
            + "".join(f"<span class='chip'>{c}</span>" for c in s["chips"]) + "</div>")
    else:
        pdp(f"pdp-{k}-02-benefits",
            f"<div class='bg' style='background:radial-gradient(ellipse at 30% 60%,#fff 0%,var(--ivory) 70%)'></div>"
            f"<div class='abs' style='left:70px;top:0;width:380px;height:930px'>"
            f"<img class='cut' src='{IMG['c_' + k]}' style='height:820px'></div>"
            f"<div class='abs' style='left:500px;top:150px;width:440px'><div class='eyebrow'>{s['name']}</div>"
            f"<div class='d' style='font-size:84px;margin-top:26px'>{s['head']}</div>"
            f"<p style='font-size:22px;line-height:1.45;color:var(--ink2);margin-top:30px'>{s['line']}</p>"
            f"<div style='display:flex;flex-direction:column;align-items:flex-start;gap:12px;font-size:17px;margin-top:44px'>"
            + "".join(f"<span class='chip'>{c}</span>" for c in s["chips"]) + "</div></div>")
    # 03 ritual (this SKU highlighted)
    pdp(f"pdp-{k}-03-ritual",
        f"<div class='abs' style='left:0;right:0;top:70px;text-align:center'><div class='eyebrow'>The Golden Glow Ritual</div>"
        f"<div class='d' style='font-size:58px;margin-top:20px'>Four steps, every morning</div>"
        f"<p style='font-size:19px;color:var(--ink2);margin-top:16px'>For normal to dry skin</p></div>"
        f"<div class='abs' style='left:40px;top:300px'>{ritual_row(920, 640, highlight=k)}</div>")
    # 04 how to use
    pdp(f"pdp-{k}-04-how-to-use", bg(s["life"], s["lifepos"], "right:50%") +
        f"<div class='abs' style='left:500px;top:0;width:500px;height:1000px;background:var(--paper)'></div>"
        f"<div class='abs' style='left:560px;top:110px;width:390px'><div class='eyebrow'>How to use</div>"
        f"<div class='d' style='font-size:50px;margin-top:20px'>{s['name']}</div><div class='rule' style='margin:34px 0'></div>"
        + "".join(f"<div style='display:flex;gap:22px;margin-bottom:34px'><div class='d' style='font-size:44px;color:var(--gold);"
                  f"width:44px'>{i+1}</div><p style='font-size:21px;line-height:1.45;padding-top:8px'>{t}</p></div>"
                  for i, t in enumerate(s["how"])) + "</div>")
    # 05 lifestyle (clean, no text)
    pdp(f"pdp-{k}-05-lifestyle", bg(s["life"], s["lifepos"]))
    # 06 complete the ritual (kit upsell)
    pdp(f"pdp-{k}-06-kit",
        f"<div class='abs' style='left:0;right:0;top:80px;text-align:center'><div class='eyebrow'>Complete the ritual</div>"
        f"<div class='d' style='font-size:62px;margin-top:20px'>Golden Glow Ritual</div>"
        f"<p style='font-size:20px;color:var(--ink2);margin:18px auto 0;width:640px;line-height:1.45'>{KIT_LINE}</p></div>"
        f"<img class='abs' src='{IMG['c_kit']}' style='left:130px;bottom:70px;width:740px'>")

# serum extras: texture + scale
pdp("pdp-serum-07-texture", bg("macser", "50% 50%") + scrim("180deg", .0, .0) +
    "<div class='bg' style='background:linear-gradient(0deg,rgba(42,33,25,.55) 0%,rgba(42,33,25,0) 38%)'></div>"
    "<div class='abs' style='left:64px;bottom:64px;color:#FBF8F2'><div class='d' style='font-size:70px'>Gold, suspended.</div>"
    "<p style='font-size:22px;margin-top:14px;opacity:.92'>Gold flakes held in a crystal-clear gel.</p></div>")
# kit set: ritual (no highlight), what's inside, gifting, lifestyle
pdp("pdp-kit-02-whats-inside", bg("four", "50% 50%") +
    "<div class='abs' style='left:36px;bottom:36px;width:520px;padding:26px 30px;background:rgba(251,248,242,.93);"
    "border-radius:16px'><div class='eyebrow' style='--eb:12px'>What's inside the box</div>"
    "<div style='display:grid;grid-template-columns:1fr 1fr;gap:18px 26px;margin-top:20px'>"
    + "".join(f"<div><div class='eyebrow' style='--eb:10px;color:var(--ink2)'>{SKU[k]['n']} {SKU[k]['step']}</div>"
              f"<div class='d' style='font-size:22px;margin-top:6px'>{SKU[k]['name']} <span style='font:400 14px Inter;"
              f"color:var(--ink2)'>{SKU[k]['size']}</span></div></div>" for k in ORDER) + "</div></div>")
pdp("pdp-kit-03-ritual",
    "<div class='abs' style='left:0;right:0;top:70px;text-align:center'><div class='eyebrow'>The Golden Glow Ritual</div>"
    "<div class='d' style='font-size:58px;margin-top:20px'>Four steps, every morning</div>"
    f"<p style='font-size:19px;color:var(--ink2);margin:16px auto 0;width:640px'>{KIT_LINE}</p></div>"
    f"<div class='abs' style='left:40px;top:320px'>{ritual_row(920, 620)}</div>")
pdp("pdp-kit-04-gifting", bg("gift", "50% 60%") +
    "<div class='bg' style='background:linear-gradient(180deg,rgba(42,33,25,.55) 0%,rgba(42,33,25,0) 30%)'></div>"
    "<div class='abs' style='left:0;right:0;top:60px;text-align:center;color:#FBF8F2'><div class='eyebrow' style='color:#E8D39A'>"
    "Ready to gift</div><div class='d' style='font-size:60px;margin-top:16px'>A gift of gold</div></div>")
pdp("pdp-kit-05-lifestyle", bg("hero", "50% 28%"))

# =========================== A9. AMAZON A+ (970 wide @1) ===================================================
add("aplus-01-header", "Amazon A+ content", 970, 600, 1, bg("web", "62% 50%") + scrim("90deg", .95, .8, mid=28, end=50) +
    "<div class='abs' style='left:52px;top:150px;width:360px'><div class='eyebrow' style='--eb:11px'>Skin Miracle · Pure Gold</div>"
    "<div class='d' style='font-size:58px;margin-top:18px'>Gold, suspended.</div>"
    f"<p style='font-size:16px;line-height:1.5;color:var(--ink2);margin-top:18px'>{KIT_LINE}</p></div>")
add("aplus-02-ritual", "Amazon A+ content", 970, 300, 1,
    "<div class='abs' style='left:40px;top:44px;width:250px'><div class='eyebrow' style='--eb:10px'>The ritual</div>"
    "<div class='d' style='font-size:34px;margin-top:12px'>Four steps, every morning</div>"
    "<p style='font-size:13px;color:var(--ink2);margin-top:10px'>For normal to dry skin</p></div>"
    f"<div class='abs' style='left:300px;top:22px'>{ritual_row(640, 270, fs=.62)}</div>")
add("aplus-03-texture", "Amazon A+ content", 970, 300, 1, bg("macser", "50% 62%") +
    "<div class='bg' style='background:linear-gradient(90deg,rgba(42,33,25,.62) 0%,rgba(42,33,25,0) 55%)'></div>"
    "<div class='abs' style='left:44px;top:92px;color:#FBF8F2'><div class='d' style='font-size:40px'>Clear gel. Real glow.</div>"
    "<p style='font-size:15px;margin-top:12px;opacity:.9'>Gold flakes held in a crystal-clear gel.</p></div>")

# =========================== C. PAID SOCIAL (1080 wide @1) =================================================
def ad(name, w, h, key, pos, head, sub, price, cta="Shop now", side="right", vpos="bottom"):
    """Dark-scrim ad; text sits on the side of the frame the product doesn't occupy."""
    safe_top = 250 if h >= 1900 else 70
    safe_bot = 340 if h >= 1900 else 70
    grad = "0deg" if vpos == "bottom" else "180deg"
    sc = (f"<div class='bg' style='background:linear-gradient({grad},rgba(30,22,14,.74) 0%,rgba(30,22,14,.35) 30%,"
          f"rgba(30,22,14,0) 50%)'></div>")
    box = "left:540px;right:64px" if side == "right" else "left:64px;right:540px"
    if side == "full":
        box = "left:70px;right:70px"
    al = "right" if side == "right" else "left"
    place = f"bottom:{safe_bot + 110}px" if vpos == "bottom" else f"top:{safe_top}px"
    txt = (f"<div class='abs' style='{box};{place};color:#FBF8F2;text-align:{al}'>"
           f"<div class='eyebrow' style='--eb:17px;color:#E8D39A'>Skin Miracle · Pure Gold</div>"
           f"<div class='d' style='font-size:84px;margin-top:20px'>{head}</div>"
           f"<p style='font-size:28px;line-height:1.4;margin-top:18px;opacity:.92'>{sub}</p></div>")
    foot = (f"<div class='abs' style='left:64px;right:64px;bottom:{safe_bot}px;display:flex;align-items:center;"
            f"justify-content:space-between;color:#FBF8F2'><span style='font-size:30px;font-weight:600'>{price}</span>"
            f"<span class='btn' style='font-size:28px;background:#FBF8F2;color:#2A2119'>{cta}</span></div>")
    extra = ("<div class='bg' style='background:linear-gradient(0deg,rgba(30,22,14,.6) 0%,rgba(30,22,14,0) 22%)'></div>"
             if vpos == "top" else "")
    add(name, "Paid social ads", w, h, 1, bg(key, pos) + sc + extra + txt + foot)


ad("ad-serum-1x1", 1080, 1080, "hero", "50% 24%", "Gold,<br>suspended.", "Pure Gold Serum keeps skin hydrated, soft and smooth.",
   "₹1,840 · 30 ml")
ad("ad-serum-4x5", 1080, 1350, "hero", "50% 30%", "Gold,<br>suspended.", "Pure Gold Serum keeps skin hydrated, soft and smooth.",
   "₹1,840 · 30 ml")
ad("ad-serum-9x16", 1080, 1920, "hero916", "50% 50%", "Gold, suspended.",
   "Pure Gold Serum keeps skin hydrated, soft and smooth.", "₹1,840 · 30 ml", side="full")
ad("ad-kit-4x5", 1080, 1350, "gift", "50% 70%", "A gift of gold.", KIT_LINE,
   "₹3,445 <s style='opacity:.6;font-weight:400'>₹4,921</s>", cta="Shop the ritual", side="full", vpos="top")
ad("ad-ugc-4x5", 1080, 1350, "selfie", "50% 30%", "My step<br>three.", "Pure Gold Serum, every morning after cleanse and tone.",
   "₹1,840", side="left")
ad("ad-cream-1x1", 1080, 1080, "upward", "50% 30%", "Massage<br>upward.", "Pure Gold Day Cream nourishes and moisturises skin.",
   "₹899 · 20 g")

# =========================== D. ORGANIC SOCIAL ===========================================================
def slide(i, body):
    add(f"carousel-ritual-{i}", "Organic social: ritual carousel (4:5)", 1080, 1350, 1, body)


slide(1, bg("four", "50% 50%") +
      "<div class='bg' style='background:linear-gradient(180deg,rgba(247,242,232,.95) 0%,rgba(247,242,232,0) 34%)'></div>"
      "<div class='abs' style='left:80px;top:90px'><div class='eyebrow' style='--eb:18px'>Swipe for the ritual →</div>"
      "<div class='d' style='font-size:104px;margin-top:26px'>Your four-step<br>golden glow</div></div>")
for j, k in enumerate(ORDER):
    s = SKU[k]
    slide(j + 2, "<div class='bg' style='background:radial-gradient(ellipse at 70% 60%,#fff 0%,var(--ivory) 65%)'></div>"
          f"<div class='abs' style='left:80px;top:110px;width:520px'><div class='d' style='font-size:180px;color:var(--gold2)'>{s['n']}</div>"
          f"<div class='eyebrow' style='--eb:20px;margin-top:20px'>{s['step']}</div>"
          f"<div class='d' style='font-size:70px;margin-top:22px'>{s['name']}</div>"
          f"<p style='font-size:30px;line-height:1.45;color:var(--ink2);margin-top:30px'>{s['line']}</p></div>"
          f"<div class='abs' style='left:620px;top:0;width:400px;height:1250px'>"
          f"<img class='cut' src='{IMG['c_' + k]}' style='{'width:380px' if k == 'cream' else 'height:' + str(int(SCALE_H[k] / 14.5 * 1000)) + 'px'}'></div>")
slide(6, "<div class='abs' style='left:0;right:0;top:110px;text-align:center'><div class='eyebrow' style='--eb:18px'>All four in one box</div>"
      "<div class='d' style='font-size:92px;margin-top:24px'>Golden Glow Ritual</div>"
      f"<p style='font-size:30px;color:var(--ink2);margin:24px auto 0;width:820px;line-height:1.4'>{KIT_LINE}</p></div>"
      f"<img class='abs' src='{IMG['c_kit']}' style='left:150px;top:520px;width:780px'>"
      "<div class='abs' style='left:0;right:0;bottom:80px;text-align:center'><span class='btn' style='font-size:30px'>Shop the ritual · link in bio</span></div>")


def story(i, key, pos, head, sub, cta=None):
    add(f"story-{i}", "Organic social: story pack (9:16)", 1080, 1920, 1, bg(key, pos) +
        "<div class='bg' style='background:linear-gradient(0deg,rgba(30,22,14,.66) 0%,rgba(30,22,14,0) 40%)'></div>"
        f"<div class='abs' style='left:80px;right:80px;bottom:{340 + (110 if cta else 0)}px;color:#FBF8F2'>"
        f"<div class='d' style='font-size:92px'>{head}</div><p style='font-size:34px;margin-top:20px;opacity:.92'>{sub}</p></div>"
        + (f"<div class='abs' style='left:0;right:0;bottom:340px;text-align:center'><span class='btn' style='font-size:32px;"
           f"background:#FBF8F2;color:#2A2119'>{cta}</span></div>" if cta else ""))


story(1, "hero916", "50% 50%", "Gold, suspended.", "The Pure Gold ritual by Skin Miracle.")
story(2, "apply", "50% 40%", "Step three.", "Pure Gold Serum, pressed onto the cheekbone.")
story(3, "shelf", "50% 50%", "The whole ritual.", "Cleanse, tone, treat, moisturise.", cta="Shop the kit")

ICONS = {
    "Ritual": "<circle cx='50' cy='50' r='22' fill='none' stroke='currentColor' stroke-width='2.4'/>"
              "<circle cx='50' cy='50' r='6' fill='currentColor'/>",
    "Serum": "<rect x='40' y='22' width='20' height='56' rx='3' fill='none' stroke='currentColor' stroke-width='2.4'/>"
             "<line x1='40' y1='40' x2='60' y2='40' stroke='currentColor' stroke-width='2.4'/>"
             "<line x1='40' y1='64' x2='60' y2='64' stroke='currentColor' stroke-width='2.4'/>",
    "Texture": "<path d='M50 22 C 62 40, 68 50, 68 60 A 18 18 0 0 1 32 60 C 32 50, 38 40, 50 22 Z' fill='none' "
               "stroke='currentColor' stroke-width='2.4'/>",
    "Gifting": "<rect x='26' y='42' width='48' height='34' fill='none' stroke='currentColor' stroke-width='2.4'/>"
               "<rect x='22' y='32' width='56' height='10' fill='none' stroke='currentColor' stroke-width='2.4'/>"
               "<line x1='50' y1='32' x2='50' y2='76' stroke='currentColor' stroke-width='2.4'/>",
    "Shop": "<path d='M30 38 h40 l-4 38 h-32 z' fill='none' stroke='currentColor' stroke-width='2.4'/>"
            "<path d='M40 38 v-6 a10 10 0 0 1 20 0 v6' fill='none' stroke='currentColor' stroke-width='2.4'/>",
}
for nm, svg in ICONS.items():
    add(f"highlight-{nm.lower()}", "Organic social: highlight covers", 1080, 1080, 1,
        "<div class='bg' style='background:radial-gradient(circle at 50% 45%,#FFFDF8 0%,var(--ivory) 60%,#EADFC8 100%)'></div>"
        f"<svg class='abs' viewBox='0 0 100 100' style='left:290px;top:250px;width:500px;height:500px;color:var(--gold)'>{svg}</svg>"
        f"<div class='abs eyebrow' style='left:0;right:0;bottom:200px;text-align:center;--eb:40px'>{nm}</div>")

for nm, key, pos in [("post-ugc-selfie", "selfie", "50% 32%"), ("post-ugc-shelf", "shelf", "50% 50%"),
                     ("post-glow", "glow", "50% 40%"), ("post-texture", "macser", "50% 50%")]:
    add(nm, "Organic social: feed posts (4:5, no type)", 1080, 1350, 1, bg(key, pos))
add("post-profile", "Organic social: profile image", 1080, 1080, 1,
    "<div class='bg' style='background:var(--ivory)'></div>"
    f"<img class='abs' src='{IMG['c_serum']}' style='left:445px;top:150px;height:780px'>")

# =========================== G / H / I. WEB, EMAIL, RETAIL ================================================
add("web-hero-desktop", "Website", 1920, 800, 1, bg("web", "70% 42%") + scrim("90deg", .96, .8, mid=30, end=48) +
    "<div class='abs' style='left:140px;top:200px;width:640px'><div class='eyebrow' style='--eb:15px'>Skin Miracle · Pure Gold</div>"
    "<div class='d' style='font-size:104px;margin-top:26px'>Gold, suspended.</div>"
    f"<p style='font-size:24px;line-height:1.5;color:var(--ink2);margin-top:26px;width:520px'>{KIT_LINE}</p>"
    "<div style='margin-top:40px;display:flex;gap:16px;font-size:20px'><span class='btn'>Shop the ritual</span>"
    "<span class='btn' style='background:transparent;color:var(--ink);border:1px solid var(--ink)'>Pure Gold Serum</span></div></div>")
add("web-hero-mobile", "Website", 1080, 1350, 1, bg("hero", "50% 20%", "bottom:430px") +
    "<div class='abs' style='left:0;right:0;bottom:0;height:450px;background:var(--paper)'></div>"
    "<div class='abs' style='left:70px;right:70px;bottom:70px'><div class='eyebrow' style='--eb:17px'>Skin Miracle · Pure Gold</div>"
    "<div class='d' style='font-size:84px;margin-top:18px'>Gold, suspended.</div>"
    f"<p style='font-size:28px;line-height:1.45;color:var(--ink2);margin-top:16px'>{KIT_LINE}</p>"
    "<div style='margin-top:26px;font-size:26px'><span class='btn'>Shop the ritual</span></div></div>")
add("web-ritual-band", "Website", 1920, 640, 1,
    "<div class='abs' style='left:140px;top:150px;width:480px'><div class='eyebrow' style='--eb:14px'>The Golden Glow Ritual</div>"
    "<div class='d' style='font-size:64px;margin-top:20px'>Four steps,<br>every morning</div>"
    "<p style='font-size:20px;color:var(--ink2);margin-top:20px'>For normal to dry skin</p></div>"
    f"<div class='abs' style='left:720px;top:40px'>{ritual_row(1080, 570, fs=1)}</div>")
add("email-header", "Email", 600, 300, 2, bg("web", "72% 40%") + scrim("90deg", .95, .8, mid=30, end=52) +
    "<div class='abs' style='left:36px;top:58px;width:250px'><div class='eyebrow' style='--eb:9px'>Skin Miracle · Pure Gold</div>"
    "<div class='d' style='font-size:40px;margin-top:12px'>Gold, suspended.</div>"
    "<p style='font-size:12.5px;line-height:1.5;color:var(--ink2);margin-top:10px'>Four steps with gold-infused formulas.</p>"
    "<div style='margin-top:16px;font-size:12px'><span class='btn'>Shop the ritual</span></div></div>")
add("email-ritual-row", "Email", 600, 260, 2, f"<div class='abs' style='left:20px;top:14px'>{ritual_row(560, 240, fs=.6)}</div>")
add("retail-shelf-strip", "Retail / print", 1200, 240, 2,
    "<div class='bg' style='background:linear-gradient(90deg,var(--paper),var(--ivory))'></div>"
    "<div class='abs' style='left:0;right:0;top:0;height:6px;background:var(--gold2)'></div>"
    "<div class='abs' style='left:44px;top:62px'><div class='brand' style='font-size:15px'>Skin Miracle</div>"
    "<div class='d' style='font-size:48px;margin-top:10px'>Pure Gold</div></div>"
    "<div class='abs' style='left:330px;top:78px;width:330px'><p style='font-size:17px;line-height:1.45;color:var(--ink2)'>"
    "The four-step golden glow ritual: cleanse, tone, treat, moisturise.</p></div>"
    f"<div class='abs' style='left:700px;top:22px'>{ritual_row(460, 300, label=False)}</div>")
add("retail-poster-a4", "Retail / print", 1240, 1754, 1, bg("hero", "50% 30%", "bottom:620px") +
    "<div class='abs' style='left:0;right:0;bottom:0;height:640px;background:var(--paper)'></div>"
    "<div class='abs' style='left:90px;top:1180px'><div class='brand' style='font-size:20px'>Skin Miracle</div>"
    "<div class='d' style='font-size:96px;margin-top:14px'>Gold, suspended.</div></div>"
    f"<div class='abs' style='left:90px;top:1400px;width:420px'><p style='font-size:24px;line-height:1.5;color:var(--ink2)'>{KIT_LINE}</p>"
    "<p style='font-size:30px;font-weight:600;margin-top:22px'>Golden Glow Ritual ₹3,445</p></div>"
    f"<div class='abs' style='left:560px;top:1370px'>{ritual_row(620, 360, fs=.62)}</div>")

# ---- write ------------------------------------------------------------------------------------------------
os.makedirs(os.path.join(HERE, "html"), exist_ok=True)
man = []
for name, group, w, h, scale, html in PAGES:
    open(os.path.join(HERE, "html", name + ".html"), "w").write(html)
    man.append({"name": name, "group": group, "w": w, "h": h, "scale": scale})
json.dump(man, open(os.path.join(HERE, "manifest.json"), "w"), indent=1)
print(len(man), "pages")
