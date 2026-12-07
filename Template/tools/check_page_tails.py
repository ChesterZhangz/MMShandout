#!/usr/bin/env python3
"""Report pages whose text block ends well above the bottom margin.

    python3 Template/tools/check_page_tails.py file.pdf ... [--limit 0.25]

Renders each page at 30 dpi, finds the lowest inked row above the footer and
prints pages (other than the last) whose unused text height exceeds the limit.
"""
import subprocess, sys, tempfile, glob, os
import numpy as np
from PIL import Image

def tails(pdf):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['pdftoppm', '-r', '30', '-gray', '-png', pdf, os.path.join(d, 'p')], check=True)
        files = sorted(glob.glob(os.path.join(d, 'p-*.png')), key=lambda s: int(s.rsplit('-', 1)[1][:-4]))
        out = []
        for f in files:
            a = np.asarray(Image.open(f), dtype=float)
            h = a.shape[0]
            top, bottom = int(h * 22 / 297), int(h * (297 - 22) / 297)   # text block without header/footer
            rows = np.where((a[top:bottom] < 200).sum(axis=1) > 0)[0]
            last = rows.max() + top if len(rows) else top
            out.append(1 - (last - top) / (bottom - top))
        return out

def main(args):
    limit = 0.25
    if '--limit' in args:
        i = args.index('--limit'); limit = float(args[i + 1]); del args[i:i + 2]
    for pdf in args:
        t = tails(pdf)
        bad = [(i + 1, round(x, 2)) for i, x in enumerate(t[:-1]) if x > limit]
        print(f'{pdf}: {len(t)} pages', bad if bad else 'OK')

if __name__ == '__main__':
    main(sys.argv[1:])
