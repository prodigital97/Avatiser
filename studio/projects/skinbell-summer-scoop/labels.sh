#!/bin/sh
# Label transplant for the two shots where Kling scrambled a horizontal bottle's label (C2, C6b): the correct,
# front-on label of C8 is rotated, fitted and relit onto each (studio/tools/label_transplant.py).
# The blanks paint out the ice cream touching C8's label corners.   usage: sh labels.sh STILLS_DIR
S=${1:?stills dir}; T=$(dirname "$0")/../../tools/label_transplant.py
SRC="$S/C8-drizzle.png 620,1062,918,2088"
BLANK="--blank 590,1880,652,2115 590,1990,668,2115 895,1875,925,2115 900,1040,925,1110"
python3 $T $SRC "$S/C2-wink.png" 523,1816,1288,2075 "$S/C2-wink_fixed.png" --rotate 90 --pad 7 --border $BLANK
python3 $T $SRC "$S/C6b-hold.png" 950,565,2104,907 "$S/C6b-hold_fixed.png" --rotate 90 --pad 7 --border $BLANK
