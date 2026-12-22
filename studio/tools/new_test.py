#!/usr/bin/env python3
"""Start a style test: makes its folder and brief, and adds a row to "Style Tests.csv".

  python studio/tools/new_test.py --list
  python studio/tools/new_test.py "Skincare - Serum" "Brand Product" forgotten-item-story [--ref LINK]

Tests live in "1 By Category/<category>/<product>/Style - <style>" at the top of this folder and stay on this
computer (git-ignored). Styles come from studio/STYLES.md; any other name starts a blank style.
"""
import argparse, csv, datetime, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
COLS = ["Date", "Category", "Brand", "Product", "Style", "Length (s)", "Image model", "Video model", "Cost (USD approx)", "Status", "What worked", "What to improve"]

def styles():
    t = open(os.path.join(ROOT, "studio", "STYLES.md"), encoding="utf-8").read()
    return {m[1]: (m[2].strip(), m[3].strip()) for m in re.finditer(r"^## ([a-z0-9-]+): (.+)\n([\s\S]*?)(?=^## |\Z)", t, re.M)}

def safe(s):
    s = re.sub(r'[<>:"/\\|?*]+', " ", s); s = re.sub(r"\s+", " ", s).strip(" .")
    if not s: sys.exit("Category, product and style need at least one letter or number.")
    return s

def main():
    S = styles(); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("category", nargs="?"); p.add_argument("product", nargs="?"); p.add_argument("style", nargs="?")
    p.add_argument("--ref", default=""); p.add_argument("--brand", default=""); p.add_argument("--list", action="store_true"); a = p.parse_args()
    if a.list or not a.style:
        print("Styles:"); [print(f"  {k:24s}{n}") for k, (n, _) in S.items()]; return
    name, recipe = S.get(a.style.lower().strip(), (a.style, "New style: describe the idea, shots, length and sound here."))
    d = os.path.join(ROOT, "1 By Category", safe(a.category), safe(a.product), "Style - " + safe(name))
    if os.path.exists(d): sys.exit("Already exists: " + d)
    for f in ("0 Reference", "1 Final", "2 Images", "3 Clips", "4 Sound", "5 Prompts and Notes"): os.makedirs(os.path.join(d, f))
    with open(os.path.join(d, "5 Prompts and Notes", "BRIEF.md"), "w", encoding="utf-8") as f:
        f.write(f"# {a.product}: {name}\n\n- Category: {a.category}\n- Product link, real size and price:\n- Reference: {a.ref}\n- Model or face:\n- Text and call to action:\n- Budget:\n\n"
                f"## Style recipe\n{recipe}\n\n## Result\n- Cost:\n- What worked:\n- What to improve:\n")
    t = os.path.join(ROOT, "Style Tests.csv"); new = not os.path.exists(t)
    try:
        with open(t, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new: w.writerow(COLS)
            w.writerow([datetime.date.today().isoformat(), a.category, a.brand, a.product, name, "", "", "", "", "Brief", "", ""])
    except PermissionError: print('Folder made, but "Style Tests.csv" is open in another program. Close it and add the row by hand.')
    print("Created:", d)

if __name__ == "__main__": main()
