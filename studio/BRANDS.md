# Which studio a project belongs to

Work is split between two studio brands and two Claude sessions.

| Studio | Covers | Session |
|---|---|---|
| **Fourthwave Studio** | Beauty and cosmetics: skincare, makeup, haircare (hair tools included), fragrance, suncare, body care, nails | The Fourthwave Studio session (beauty and cosmetics only) |
| **Avatiser** (avatiser.com) | Everything else: fashion and apparel, accessories, jewellery, footwear, home, food and drink, tech, lifestyle, services | The Avatiser "Other Products" session |

A project's deliverables (watermarks, end cards, captions, credits, case-study copy) carry the brand of the studio it belongs to. Don't mix the two brands in one deliverable.

If a product sits on the boundary (for example, a fragrance-and-fashion collaboration), ask which studio it is for.

## Existing projects (`studio/projects/`)

| Project | What it is | Studio |
|---|---|---|
| `fourthwave-reels` | Client reels with UGC hooks; IKONIC dryer and straightener Blender breakdowns | Fourthwave Studio |
| `skinbell-every-two-hours`, `skinbell-real-or-ai`, `skinbell-summer-scoop`, `skinbell-sun-clock`, `skinbell-sun-ritual` | SkinBell suncare | Fourthwave Studio |
| `olivia-suncare` | Olivia suncare | Fourthwave Studio |
| `holding-water`, `pool-blue`, `the-melt` | GYK hydration skincare | Fourthwave Studio |
| `salt-court` | Fashion editorial, Trapani salt pans | Avatiser |
| `walking-pace` | Nicobar fashion, Darjeeling toy train | Avatiser |
| `_template` | Beauty brief template (`/beauty`) | Fourthwave Studio |
| `_template-fashion` | Fashion brief template (`/campaign`) | Avatiser |

The tools are shared by both studios: `studio/tools/` (renderers, the Kie and Poyo runners, `phone_look.py`, `clip_reel.py`), `studio/previs/` and the Blender scripts. Each project keeps its own `ledger.csv` of generation spend.
