"""Free clean-up of the four approved stills into matching 1080x1920 start frames. Usage: python3 start_frames.py WORK (reads WORK/lock, writes WORK/start)"""
import sys, os, cv2, numpy as np
W = sys.argv[1].rstrip("/") + "/"; os.makedirs(W + "start", exist_ok=True)
rd = lambda n: cv2.imread(W + f"lock/{n}.png"); K = 1504 / 1456
def lab(im): return cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
def bgr(l): return (np.clip(cv2.cvtColor(l, cv2.COLOR_LAB2BGR), 0, 1) * 255).round().astype(np.uint8)
def cloth(l, box):  # soft mask of the coral linen: redder than skin, less yellow
    h = np.degrees(np.arctan2(l[..., 2], l[..., 1])); c = np.hypot(l[..., 1], l[..., 2])
    m = ((h > -5) & (h < 41) & (c > 14) & (l[..., 1] > 13)).astype(np.float32); z = np.zeros_like(m); x0, y0, x1, y1 = [int(v * K) for v in box]; z[y0:y1, x0:x1] = 1
    m = cv2.morphologyEx(m * z, cv2.MORPH_OPEN, np.ones((9, 9))); return cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25))), (0, 0), 5)[..., None]
def smudge(im):
    m = np.zeros(im.shape[:2], np.uint8)
    for x0, y0, x1, y1 in ((1165, 2228, 1385, 2312), (1425, 2225, 1456, 2262)): m[int(y0 * K):int(y1 * K), int(x0 * K):int(x1 * K)] = 255
    f = cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA).astype(np.float32); g = np.random.default_rng(1).normal(0, 2.2, im.shape[:2])[..., None]
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 3)[..., None]; return np.clip(im * (1 - a) + (f + g) * a, 0, 255).astype(np.uint8)
def out(im, name, z=1.0, cx=.5, cy=.5):
    h, w = im.shape[:2]; cw = min(w, h * 9 / 16) / z; ch = cw * 16 / 9; x = np.clip(cx * w - cw / 2, 0, w - cw); y = np.clip(cy * h - ch / 2, 0, h - ch)
    cv2.imwrite(W + f"start/{name}.png", cv2.resize(im[int(y):int(y + ch), int(x):int(x + cw)], (1080, 1920), interpolation=cv2.INTER_AREA if cw > 1080 else cv2.INTER_LANCZOS4))
back = smudge(rd("back")); lb = lab(back); mb = cloth(lb, (470, 1100, 940, 2150)); tgt = (lb[..., 1:] * (mb > .8)).sum((0, 1)) / (mb > .8).sum()
def recolour(im, box, k=1.0):
    l = lab(im); m = cloth(l, box); cur = (l[..., 1:] * (m > .8)).sum((0, 1)) / (m > .8).sum(); print("cloth a,b", cur.round(1), "->", tgt.round(1)); l[..., 1:] += m * (tgt - cur) * k; return bgr(l), m
leave, ml = recolour(smudge(rd("leave")), (300, 850, 1040, 2150)); lift, mt = recolour(rd("lift"), (270, 740, 1150, 2571), .7)
op = rd("open_v2"); lo = lab(op); m = np.zeros(lo.shape[:2], np.float32); m[int(1.03 * 1740):, int(1.03 * 1080):] = 1  # tube corner: a little duller, to sit in the soft light
sat = np.hypot(lo[..., 1], lo[..., 2]); m = cv2.GaussianBlur(m, (0, 0), 25) * np.clip((sat - 24) / 14, 0, 1); lo[..., 1:] *= 1 - .2 * m[..., None]; lo[..., 0] *= 1 - .05 * m
out(bgr(lo), "open", 1.01); out(leave, "leave", 1.05, .5, .52); out(back, "back", 1.05, .5, .52); out(lift, "lift", 1.45, .48, .335)
S = [cv2.imread(W + f"start/{n}.png") for n in ("open", "leave", "lift", "back")]; cv2.imwrite(W + "start/four.png", np.hstack([cv2.resize(s, (720, 1280), interpolation=cv2.INTER_AREA) for s in S]))
