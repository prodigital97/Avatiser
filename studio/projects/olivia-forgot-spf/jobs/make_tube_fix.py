"""Second edit of the opening frame: smaller, muted, softer tube. Usage: WORK=<dir> python3 make_tube_fix.py OUT.json"""
import json, os, sys
W = os.environ["WORK"].rstrip("/") + "/"
pr = ("Edit @image_1. Change only the sunscreen tube on the ledge and its reflection; every other pixel stays the same: the woman, face, skin, hands, earring, top, curtains, brass mirror edge, ledge, light, colours, grain, framing. "
 "Make the tube clearly smaller: shrink it to 60 percent of its present height and width, standing on the same spot of the pale ledge near its front edge at the right. Its top now ends just above the brass mirror edge, well below her elbow; the brass frame, the mirror and her arm are visible where the larger tube used to be. Its reflection shrinks in the same way: a small plain turquoise back of the tube just behind it. "
 "Same product as @image_2 with the same label, upright and facing the camera. It sits in this scene: slightly out of focus, colours a little duller and warmer, lit by the soft window light from behind, with a soft contact shadow. No other products or text.")
json.dump([{"label": "open_v2", "kind": "image", "body": {"model": "seedream-5.5", "prompt": pr, "aspect_ratio": "9:16", "resolution": "2k", "n": 1, "files": [W + "lock/lock_open.png", W + "p4.png"]}}], open(sys.argv[1], "w"), indent=1)
