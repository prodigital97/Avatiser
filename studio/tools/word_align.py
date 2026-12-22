"""Word and lip-sound times for a clean voice line, offline (pip install pocketsphinx).

python3 studio/tools/word_align.py VOICE_16k_mono.wav "the exact words, lower case"
Use the output with lip_retime.py."""
import sys, wave
from pocketsphinx import Decoder
EXTRA = {"skincare": "S K IH N K EH R", "vadodara": "V AH D OW D AH R AA", "olivia": "OW L IH V IY AH", "overcomplicating": "OW V ER K AA M P L AH K EY T IH NG"}
LIPS = ("M", "P", "B", "F", "V", "AE", "OW", "UW", "W")
def align(path, text):
    w = wave.open(path); b = w.readframes(w.getnframes()); d = Decoder(lm=None, loglevel="FATAL", beam=1e-80, wbeam=1e-60, pbeam=1e-80)
    for k, v in EXTRA.items():
        if k in text.split() and d.lookup_word(k) is None: d.add_word(k, v, True)
    d.set_align_text(text)
    for second in (0, 1):
        if second: d.set_alignment()
        d.start_utt(); d.process_raw(b, full_utt=True); d.end_utt()
    return [(x.name, x.start / 100, (x.start + x.duration) / 100, [(p.name, p.start / 100, (p.start + p.duration) / 100) for p in x]) for x in d.get_alignment()]
if __name__ == "__main__":
    for n, a, b, ph in align(sys.argv[1], sys.argv[2]):
        print(f"{a:.2f}-{b:.2f} {n:18s}", " ".join(f"{p}@{s:.2f}-{e:.2f}" for p, s, e in ph if p in LIPS))
