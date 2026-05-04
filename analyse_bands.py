"""
Analyse all animation bands in Goku and Broly source sheets.
Prints band index, height, sprite count, and a sample of sprite widths
so we can identify which band = which animation state.
"""
import sys
sys.path.insert(0, 'engine')
from process_sprites import remove_bg, find_sprite_rows, find_sprites_in_band
from PIL import Image
import numpy as np
from pathlib import Path

ROOT = Path(__file__).parent
INS  = ROOT / "assets" / "ins"

def analyse(path: Path):
    print(f"\n{'='*60}")
    print(f"  {path.name}")
    print(f"{'='*60}")
    img = Image.open(path)
    print(f"  Size: {img.size[0]}x{img.size[1]}px")
    print("  Removing background...")
    transparent = remove_bg(img, tolerance=28)
    alpha = np.array(transparent)[:, :, 3]
    bands = find_sprite_rows(alpha)
    print(f"  Found {len(bands)} bands\n")
    print(f"  {'Band':>4}  {'Y1':>5}  {'Y2':>5}  {'H':>4}  {'Sprites':>7}  Widths")
    print(f"  {'-'*4}  {'-'*5}  {'-'*5}  {'-'*4}  {'-'*7}  ------")
    for i, (y1, y2) in enumerate(bands):
        sprites = find_sprites_in_band(alpha, y1, y2)
        widths = [x2-x1 for x1,y1_,x2,y2_ in sprites]
        w_str = str(widths[:8])[1:-1] if widths else "—"
        print(f"  {i:>4}  {y1:>5}  {y2:>5}  {y2-y1:>4}  {len(sprites):>7}  [{w_str}]")

for fname in [
    "Arcade - Dragon Ball Z - Fighters - Goku.png",
    "DS _ DSi - Dragon Ball Z_ Supersonic Warriors 2 - Fighters - Broly.png",
]:
    p = INS / fname
    if p.exists():
        analyse(p)
    else:
        print(f"NOT FOUND: {fname}")
