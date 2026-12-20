#!/usr/bin/env python3
"""Subset Pretendard to the characters the site uses -> site/assets/fonts/pretendard-<weight>.woff2.

Apple devices render the system font (same as the iOS app) and never download these; other
platforms get Pretendard (same as the Android app). Re-run after changing page text:
    pip install fonttools brotli
    python3 tools/subset-fonts.py /path/to/cale-design/fonts/pretendard
Characters missing from the subset fall back to the next font in the stack, so a stale subset
degrades gracefully.
"""
import glob, os, sys
from fontTools import subset

src = sys.argv[1] if len(sys.argv) > 1 else '../cale-design/fonts/pretendard'
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
chars = set(chr(c) for c in range(0x20, 0x7F))
chars |= set('·•–—‘’“”…›→←↑↓×₩%°')
for path in glob.glob(os.path.join(root, '**', '*.html'), recursive=True):
    chars |= set(open(path, encoding='utf-8').read())
chars = ''.join(sorted(c for c in chars if c.isprintable()))
out_dir = os.path.join(root, 'assets', 'fonts')
os.makedirs(out_dir, exist_ok=True)
for weight, name in [(400, 'Regular'), (600, 'SemiBold'), (700, 'Bold'), (800, 'ExtraBold')]:
    font = os.path.join(src, f'Pretendard-{name}.otf')
    if not os.path.exists(font):
        font = os.path.join(src, f'Pretendard-{name.capitalize()}.otf')
    opts = subset.Options()
    opts.flavor = 'woff2'
    opts.layout_features = ['kern', 'liga', 'calt', 'tnum', 'locl']
    opts.name_IDs = ['*']
    opts.desubroutinize = True
    f = subset.load_font(font, opts)
    s = subset.Subsetter(opts)
    s.populate(text=chars)
    s.subset(f)
    out = os.path.join(out_dir, f'pretendard-{weight}.woff2')
    subset.save_font(f, out, opts)
    print(out, os.path.getsize(out) // 1024, 'KB')
