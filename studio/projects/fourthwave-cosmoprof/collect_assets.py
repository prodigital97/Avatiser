import csv, glob, json, os, shutil, subprocess, sys
from PIL import Image
S = sys.argv[1]; G = "/home/user/Avatiser/studio/projects/gold-suspended/renders/delivery-package/Pure-Gold-Package"
OUT = os.path.join(S, "Fourthwave-Assets"); IM = os.path.join(OUT, "Images"); VI = os.path.join(OUT, "Videos")
for d in (IM, VI): os.makedirs(d, exist_ok=True)
def g(p): return sorted(glob.glob(os.path.join(S, p)))
IMAGES = [  # (prefix, files)
 ("Skinbell_EveryTwoHours", g("skinbell/final/0[1-5]-*.jpg")),
 ("Skinbell_SunClock", g("sunclock/stills/*_still.png")),
 ("Skinbell_SummerScoop", g("scoop/out2/feed/*.jpg")),
 ("Skinbell_RealLight", g("sunhours/out/feed/*.jpg")),
 ("Skinbell_SunRitual", g("ritual/stills/*_still.png")),
 ("Skinbell_SunRitual-v2", g("ritual2/stills/*_v2.png")),
 ("NuSkin_ImageCampaign", [f for f in g("nu/camp/final/*.jpg") if "00-campaign-board" not in f]),
 ("NuSkin_FilmKeys", [os.path.join(S, "nu/keys", k) for k in ["K1b-pack-cube-sun.png", "K2-pump-pearl.png", "K3-dry-rosette.png",
   "K4-unfurled-rosette.png", "K5-emulsion-macro.png", "K6-hand-swipe.png", "K7-cheek-press.png", "K8b-hero-low-v2.png"]]),
 ("NuSkin_ReelStills", g("nu/out/S[1-4]-*.png")),
 ("Olivia_CalmAtNoon", g("olivia/stills/*.png")),
 ("NOAK_LineThatStays", [os.path.join(S, "noak/out", f + ".png") for f in ["S01a-hero", "S02-hidden", "S03-tip-macro", "S04-barrel-macro",
   "S05-stroke-water", "S06-mist", "S07-tilt-float", "S09-hold", "S08-draw", "S11-eye-macro", "S10-mist-portrait"]]),
 ("NOAK_Social", g("noak/social/M1-hero-pen.png")),
 ("GYK_PoolBlue", g("gyk/send/*.jpg")),
]
for sub in sorted(os.listdir(G)):
    IMAGES.append((f"SkinMiracle_PureGold_{sub.split('-',1)[1]}", sorted(glob.glob(f"{G}/{sub}/*.jpg"))))
VIDEOS = [
 ("Olivia_UGC_client-supplied", os.path.join(S, "fw/src/v1.mp4")),
 ("Hairdryer_UGC_client-supplied", os.path.join(S, "fw/src/v2.mp4")),
 ("IKONIC_Straightener-film_client-supplied", os.path.join(S, "fw/src/v3.mp4")),
 ("IKONIC_Dryer-launch-film_client-supplied", os.path.join(S, "fw/src/v4.mp4")),
 ("IKONIC_Dryer-specs-film_client-supplied", os.path.join(S, "fw/src/v5.mp4")),
 ("IKONIC_Dryer-breakdown", os.path.join(S, "reels/IKONIC-Breakdowns/ikonic-dryer-v4-breakdown.mp4")),
 ("IKONIC_Straightener-breakdown", os.path.join(S, "reels/IKONIC-Breakdowns/ikonic-straightener-v3-breakdown.mp4")),
 ("NOAK_LineThatStays-film", os.path.join(S, "noak/NOAK-LineThatStays-17s.mp4")),
 ("Olivia_CalmAtNoon-film", os.path.join(S, "olivia/Olivia-CalmAtNoon-16s.mp4")),
 ("NuSkin_WakesOnContact-v2-film", os.path.join(S, "nu/v2/NuSkin-WakesOnContact-v2.mp4")),
 ("NuSkin_VitaminC-reel", os.path.join(S, "nu/out/NuSkin-VitaminC-reel-12s-music.mp4")),
 ("SkinMiracle_PureGold-loop-1x1", os.path.join(G, "07-video/hero-loop-1x1.mp4")),
 ("SkinMiracle_PureGold-loop-3x4", os.path.join(G, "07-video/hero-loop-3x4.mp4")),
]
for f in g("reels/Skinbell-Reels/*.mp4"):
    VIDEOS.append(("Skinbell_" + os.path.basename(f)[9:-4], f))
for f in g("fw/series/fw-series-*.mp4"):
    VIDEOS.append(("Fourthwave_OnePhoto-" + os.path.basename(f)[10:-4], f))
rows = []
for pre, fs in IMAGES:
    for f in fs:
        name = f"{pre}_{os.path.splitext(os.path.basename(f))[0]}.jpg"
        im = Image.open(f).convert("RGB"); w, h = im.size
        im.save(os.path.join(IM, name), quality=93, optimize=True)
        rows.append(["image", name, w, h, round(w / h, 3), "landscape" if w / h > 1.2 else "square" if w / h > 0.9 else "portrait", ""])
for pre, f in VIDEOS:
    name = pre + ".mp4"; shutil.copy2(f, os.path.join(VI, name))
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                                   "-of", "json", f], capture_output=True, text=True).stdout)
    w, h = p["streams"][0]["width"], p["streams"][0]["height"]
    rows.append(["video", name, w, h, round(w / h, 3), "landscape" if w / h > 1.2 else "square" if w / h > 0.9 else "portrait",
                 round(float(p["format"]["duration"]), 1)])
with open(os.path.join(OUT, "MANIFEST.csv"), "w", newline="") as fh:
    csv.writer(fh).writerows([["kind", "file", "width", "height", "aspect", "orientation", "seconds"]] + rows)
print(sum(r[0] == "image" for r in rows), "images,", sum(r[0] == "video" for r in rows), "videos")
