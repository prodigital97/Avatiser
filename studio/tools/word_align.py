import wave,sys
from pocketsphinx import Decoder
w=wave.open(sys.argv[1]);b=w.readframes(w.getnframes())
d=Decoder(lm=None)
try:d.add_word('olivia','OW L IH V IY AH',True)
except Exception:pass
d.set_align_text(sys.argv[2])
d.start_utt();d.process_raw(b,full_utt=True);d.end_utt()
d.set_alignment();d.start_utt();d.process_raw(b,full_utt=True);d.end_utt()
for x in d.get_alignment():
    print(f'{x.start/100:.2f}-{(x.start+x.duration)/100:.2f} {x.name:10s}',' '.join(f'{p.name}@{p.start/100:.2f}-{(p.start+p.duration)/100:.2f}' for p in x if p.name in('M','P','B','F','V','AE','OW','UW')))
