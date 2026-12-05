"""Free 'phone camera' pass: shadow-weighted sensor noise (luma + a little chroma), local-contrast HDR look,
mild oversharpening, slight lens vignette and a JPEG round-trip. Usage: iphoneify.py IN OUT [strength]"""
import sys, io, cv2, numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]; k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_AREA) if im.shape[0] != 1920 else im
h, w = im.shape[:2]
# Smart-HDR-ish local contrast: lift shadows a touch, compress highlights
lum = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
base = cv2.GaussianBlur(lum, (0, 0), 40)
gain = 1 + 0.18 * k * (0.5 - base)
im = im * gain[..., None]
# oversharpen (phone ISP)
blur = cv2.GaussianBlur(im, (0, 0), 1.3)
im = im + 0.45 * k * (im - blur)
# sensor noise, stronger in shadows; chroma noise subtle
rng = np.random.default_rng(7)
sh = np.clip(1.25 - lum, 0.35, 1.25)[..., None]
n_l = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.7)[..., None]
n_c = cv2.GaussianBlur(rng.normal(0, 1, (h, w, 3)).astype(np.float32), (0, 0), 1.6)
im = im + (n_l * 5.5 + n_c * 2.2) * sh * k
# mild vignette
yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
im = im * (1 - 0.07 * k * np.clip(r - 0.4, 0, None) ** 1.5)[..., None]
out = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
buf = io.BytesIO(); out.save(buf, "JPEG", quality=84); buf.seek(0)
Image.open(buf).convert("RGB").save(dst)
print(dst)
