"""Re-time a talking clip so its mouth shapes land on the voice.

python3 studio/tools/lip_retime.py IN.mp4 VOICE.(wav|mp3) OUT.mp4 "sound:mouth,sound:mouth,..."

Each pair says: the mouth shape seen at `mouth` seconds in IN belongs at `sound` seconds of the voice.
Find the sound times with word_align.py and the mouth times from a frame strip (lips closed on m, b, p).
In-between frames are made with optical flow, so the slight slow-down stays smooth. Free, no rendering."""
import subprocess, sys
import cv2, numpy as np

src, voice, out, pairs = sys.argv[1:5]
P = sorted(tuple(map(float, p.split(":"))) for p in pairs.split(","))
c = cv2.VideoCapture(src); fps = c.get(5); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f)
end = (len(F) - 1) / fps
P = [(0.0, 0.0)] + P
P.append((P[-1][0] + end - P[-1][1], end))
n = int(P[-1][0] * fps) + 1
h, w = F[0].shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); cache = {}
g = lambda i: cv2.cvtColor(F[i], cv2.COLOR_BGR2GRAY)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                      "-i", voice, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", out], stdin=subprocess.PIPE)
for k in range(n):
    s = np.interp(k / fps, [a for a, _ in P], [b for _, b in P]) * fps
    s = float(s); i = min(int(s), len(F) - 1); a = s - i
    if a < .06 or i + 1 >= len(F): f = F[i]
    elif a > .94: f = F[i + 1]
    else:
        if i not in cache: cache = {i: (dis.calc(g(i), g(i + 1), None), dis.calc(g(i + 1), g(i), None))}
        fw, bw = cache[i]
        A = cv2.remap(F[i], gx - a * fw[..., 0], gy - a * fw[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        B = cv2.remap(F[i + 1], gx - (1 - a) * bw[..., 0], gy - (1 - a) * bw[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        f = cv2.addWeighted(A, 1 - a, B, a, 0)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print(out, n, "frames", round(n / fps, 2), "s")
