#!/usr/bin/env python3
"""Static lint for HyperFrames/GSAP compositions: CSS transforms GSAP cannot take over (L-009/L-040).

A CSS `transform` that combines a zero scale with another function (e.g. `scaleX(0) rotate(-4deg)`)
yields a degenerate matrix: GSAP cannot decompose it, so a later scaleX tween never shows the element.
HyperFrames' own lint misses elements created from JavaScript strings, so this scans the whole file
(CSS blocks and JS template strings). Rule: put no transform in CSS for animated elements; set it with
gsap.set(...) and let GSAP own the full transform.

  python -I hf_transform_lint.py index.html      -> exit 1 on findings
"""
import re
import sys

ZERO_SCALE = re.compile(r"scale[XY]?\(\s*0(\.0+)?\s*(,|\))", re.I)
OTHER_FN = re.compile(r"\b(rotate[XYZ]?|skew[XY]?|translate[XYZ]?|matrix|perspective)\s*\(", re.I)
TRANSFORM = re.compile(r"transform\s*:\s*([^;}\"'`]+)", re.I)


def findings(text):
    out = []
    for m in TRANSFORM.finditer(text):
        value = m.group(1)
        if ZERO_SCALE.search(value) and OTHER_FN.search(value):
            line = text.count("\n", 0, m.start()) + 1
            out.append((line, value.strip()))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    found = findings(open(sys.argv[1], encoding="utf-8").read())
    for line, value in found:
        print(f"line {line}: transform `{value}` mixes a zero scale with another function - GSAP cannot decompose it; "
              f"remove it from CSS and use gsap.set()")
    print("PASS" if not found else f"FAIL ({len(found)})")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
