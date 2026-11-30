"""Textures for the cassette case of 'The People v. Roomba King' (tapecase.js) from its J-card (back flap | spine | front,
10 px per mm: 15 | 13 | 65 mm wide, 101 mm tall).
- case_court_front.jpg: the top of the closed case, 69 x 109 mm at 8 px/mm, the front panel under the plastic with the
  clear plastic rim around it.
- case_court_spine.jpg: the spine, turned on its side (title reads left to right), 109 x 17 mm.
Usage: python3 tools/make_tape_case.py /home/sprite/courtcase/People_v_Roomba_King_Jcard.png"""
import sys
from PIL import Image, ImageDraw, ImageFilter
src = Image.open(sys.argv[1]).convert('RGB'); S = 10
FLAP, SPINE, FRONT, H = 15, 13, 65, 101
front = src.crop(((FLAP + SPINE) * S, 0, (FLAP + SPINE + FRONT) * S, H * S))
spine = src.crop((FLAP * S, 0, (FLAP + SPINE) * S, H * S))
K = 8
# top of the case
W, L = 69 * K, 109 * K
im = Image.new('RGB', (W, L), (58, 60, 68)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W - 1, L - 1], outline=(150, 154, 164), width=3)           # the bright plastic edge
d.rectangle([6, 6, W - 7, L - 7], outline=(92, 96, 106), width=2)
fw, fh = FRONT * K, H * K
im.paste(front.resize((fw, fh), Image.LANCZOS), ((W - fw) // 2, (L - fh) // 2))
# the two little hinge ridges of the lid near the spine edge, and a faint scuff
d.line([(5, 40), (5, 120)], fill=(170, 174, 184), width=2); d.line([(5, L - 120), (5, L - 40)], fill=(170, 174, 184), width=2)
im.save('assets/img/case_court_front.jpg', quality=90)
# spine, 109 x 17 mm: the J-card spine (101 x 13) on a smoky plastic edge
sw, sh = 109 * K, 17 * K
sp = Image.new('RGB', (sw, sh), (52, 54, 62)); ds = ImageDraw.Draw(sp)
ds.rectangle([0, 0, sw - 1, sh - 1], outline=(140, 144, 154), width=3)
rot = spine.rotate(-90, expand=True).resize((H * K, SPINE * K), Image.LANCZOS)
sp.paste(rot, ((sw - H * K) // 2, (sh - SPINE * K) // 2))
sp.save('assets/img/case_court_spine.jpg', quality=90)
print(im.size, sp.size)
