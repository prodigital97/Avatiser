"""Print lip_retime.py pairs that put an approved voice line on a clip in which the model spoke the same words itself.

python3 studio/tools/voice_swap.py APPROVED_16k.wav CLIP_16k.wav "the exact words, lower case"
Pairs are approved:clip times at every word start and lip closure (m, b, p, f, v)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from word_align import align
A, B = ([w for w in align(p, sys.argv[3]) if not w[0].startswith(("<", "["))] for p in sys.argv[1:3])
assert len(A) == len(B), (len(A), len(B))
P = []
for a, b in zip(A, B):
    P.append((a[1], b[1])); 
    ca, cb = ([(p, (s + e) / 2) for p, s, e in w[3] if p in ("M", "P", "B", "F", "V")] for w in (a, b))
    if [p for p, _ in ca] == [p for p, _ in cb]: P += [(x[1], y[1]) for x, y in zip(ca, cb)]
P.append((A[-1][2], B[-1][2])); P.sort(); out = []
for a, b in P:
    if not out or (a - out[-1][0] >= .06 and b - out[-1][1] >= .03): out.append((a, b))
print("largest shift %.2f s" % max(abs(a - b) for a, b in out), file=sys.stderr)
print(",".join(f"{a:.2f}:{b:.2f}" for a, b in out))
