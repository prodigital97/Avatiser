#!/usr/bin/env python3
"""Write the five "Client: here's one photo" reels as clip_reel.py edit lists (series-*.json).

Each reel is one client clip, uncut and in order, behind a 4.4 s UGC hook. The hook is the studio host's selfie
clip with the brief as text and the client's single packshot as a card ("Client: ..."), then a jump cut to her
looking into the lens ("Me: ..."). The 16:9 films are reframed to 9:16 shot by shot (crop centre keyed to the
source time, stepping at each cut), never re-ordered or trimmed.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = {"host": "host2.mp4", "sun_ugc": "v1.mp4", "dryer_ugc": "v2.mp4", "iron_film": "v3.mp4", "dryer_film": "v4.mp4",
         "dryer_film2": "v5.mp4", "p_tube": "p_tube.png", "p_ugcdryer": "p_ugcdryer.png", "p_ikdryer": "p_ikdryer.png",
         "p_iron": "p_iron.png"}
DUR = {"sun_ugc": 15.04, "dryer_ugc": 15.04, "iron_film": 15.04, "dryer_film": 10.0, "dryer_film2": 15.04}


def steps(cuts_x):
    """[(shot_start, x), ...] -> keyframes that hold x within a shot and step at the cut."""
    keys = []
    for i, (t, x) in enumerate(cuts_x):
        keys.append([t + (0.01 if i else 0), x])
        nxt = cuts_x[i + 1][0] if i + 1 < len(cuts_x) else 99
        keys.append([nxt - 0.01, x])
    return keys


# host2.mp4: reads her phone 0-1.2 s, laughs into her hand 1.5-2.6 s, looks up 3.5 s, smirk and nod 4.4-6.7 s;
# her lips part after 6.8 s, so the "Me" slices end before that.

# crop centres per shot, from the shot breakdowns (an2/*_native_sheet.jpg); a list inside a shot is a pan
X = {
    "iron_film": steps([(0, .55), (1.0, .5), (1.42, .48), (2.29, .36), (2.62, .5), (3.46, .55), (5.5, .5), (6.42, .35),
                        (8.04, .5), (10.0, .3)])[:-1] + [[12.0, .45], [13.5, .6], [15.1, .65]],
    "dryer_film": steps([(0, .47), (1.54, .55), (2.75, .5), (3.62, .6), (4.62, .35), (5.38, .5), (6.0, .62), (6.83, .42),
                         (8.0, .5), (8.75, .33)])[:-1] + [[10.1, .45]],
    "dryer_film2": steps([(0, .48), (1.67, .52), (2.71, .45), (3.54, .38), (4.67, .62), (5.75, .5), (7.67, .45),
                          (8.92, .62), (9.67, .25), (10.67, .6), (11.29, .5)])[:-1] + [[15.1, .55]],
}

REELS = [
    {"id": "1-sunscreen-ugc", "clip": "sun_ugc", "card": "p_tube", "a": (0.0, 2.8), "b": (4.4, 6.0),
     "client": ["Client: here's one photo", "of our sunscreen. Can you", "make a UGC ad from it?"], "me": "Me: say less."},
    {"id": "2-dryer-ugc", "clip": "dryer_ugc", "card": "p_ugcdryer", "a": (0.5, 3.0), "b": (4.6, 6.3), "y": 0.4,
     "client": ["Client: here's one photo", "of our hair dryer. Need a", "creator review by Friday."], "me": "Me: on it."},
    {"id": "3-straightener-film", "clip": "iron_film", "card": "p_iron", "a": (1.0, 3.3), "b": (4.8, 6.5),
     "client": ["Client: our straightener", "on a white background.", "Make it feel premium."], "me": "Me: no notes."},
    {"id": "4-dryer-launch", "clip": "dryer_film", "card": "p_ikdryer", "a": (0.0, 2.6), "b": (5.0, 6.7),
     "client": ["Client: one packshot of", "our new dryer. Can it be", "a launch film?"], "me": "Me: easy."},
    {"id": "5-dryer-specs", "clip": "dryer_film2", "card": "p_ikdryer", "a": (0.8, 3.2), "b": (4.3, 5.9),
     "client": ["Client: same dryer photo.", "Now we need a film that", "sells the specs."], "me": "Me: watch this."},
]


def reel(r):
    a0, a1 = r["a"]; b0, b1 = r["b"]
    da, db = a1 - a0, b1 - b0
    t0 = da + db                      # the client clip starts here
    d = DUR[r["clip"]]
    main = {"t": t0, "dur": d, "clip": r["clip"], "in": 0.0}
    if r["clip"] in X:
        main["x"] = X[r["clip"]]
    if r["clip"] == "dryer_ugc":
        main["y"] = r.get("y", 0.4)
    return {
        "name": f"fw-series-{r['id']}", "size": [1080, 1920], "fps": 24, "bg": [12, 12, 14], "cover_t": 0.9,
        "clips": CLIPS,
        "video": [
            {"t": 0.0, "dur": da, "clip": "host", "in": a0},
            {"t": 0.0, "dur": da, "clip": r["card"], "in": 0.0, "still": True, "region": [350, 1105, 730, 1485],
             "radius": 28, "shadow": True, "zoom": [1.0, 1.03]},
            {"t": da, "dur": db, "clip": "host", "in": b0, "zoom": [1.04, 1.08]},
            main,
        ],
        "texts": [
            {"t": 0.0, "dur": da, "lines": r["client"], "style": "shadow", "y": 0.505, "size": 54},
            {"t": da, "dur": db, "lines": [r["me"]], "style": "shadow", "y": 0.5, "size": 64},
            {"t": t0, "dur": 1.5, "lines": ["Made from that one photo."], "style": "box", "y": 0.13, "size": 46},
        ],
        "audio": [
            {"clip": "host", "in": a0, "t": 0.0, "dur": da},
            {"clip": "host", "in": b0, "t": da, "dur": db},
            {"clip": r["clip"], "in": 0.0, "t": t0, "dur": d, "gain_db": 0, "fade_out": 0.3},
        ],
    }


# The Wan 3.0 host clip (host_wan.mp4, 5 s): reads 0-1.2 s, laughs into her hand 1.5-2.5 s, looks into the lens
# from 3.0 s, slow smirk and nod to 5.0 s. Same reels, hook slices re-timed for it.
WAN_AB = {"1-sunscreen-ugc": ((0.0, 2.6), (3.1, 4.9)), "2-dryer-ugc": ((0.3, 2.8), (3.0, 4.7)),
          "3-straightener-film": ((0.6, 2.9), (3.2, 5.0)), "4-dryer-launch": ((0.0, 2.4), (3.3, 5.0)),
          "5-dryer-specs": ((0.4, 2.9), (3.0, 4.8))}


if __name__ == "__main__":
    import sys
    wan = "wan" in sys.argv[1:]
    for r in REELS:
        if wan:
            r = dict(r, a=WAN_AB[r["id"]][0], b=WAN_AB[r["id"]][1])
        spec = reel(r)
        if wan:
            spec["clips"] = dict(spec["clips"], host="host_wan.mp4")
            spec["name"] = spec["name"].replace("fw-series-", "fw-series-wan-")
        p = os.path.join(HERE, f"series-{'wan-' if wan else ''}{r['id']}.json")
        json.dump(spec, open(p, "w"), indent=1)
        print(p)
