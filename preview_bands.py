"""
Save preview strips of candidate animation bands for visual inspection.
"""
import sys
sys.path.insert(0, 'engine')
from process_sprites import remove_bg, find_sprite_rows, find_sprites_in_band, palette_swap, strip_near_white, YANIV_RULES, OR_RULES
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from pathlib import Path

ROOT = Path(__file__).parent
INS  = ROOT / "assets" / "ins"
OUT  = ROOT / "preview_bands"
OUT.mkdir(exist_ok=True)

def save_band_preview(img, transparent, alpha, bands, band_idx, label, out_name, swap_rules=None):
    y1, y2 = bands[band_idx]
    sprites = find_sprites_in_band(alpha, y1, y2)
    if not sprites:
        return
    src = transparent if swap_rules is None else palette_swap(transparent, swap_rules)
    frames = []
    for x1, y1_, x2, y2_ in sprites[:10]:
        frame = src.crop((x1, y1, x2, y2))
        if swap_rules:
            frame = strip_near_white(frame, 235)
        frames.append(frame)

    max_h = max(f.size[1] for f in frames)
    total_w = sum(f.size[0] for f in frames) + len(frames) * 4
    strip = Image.new("RGBA", (total_w, max_h + 24), (30, 30, 40, 255))
    x = 0
    for f in frames:
        strip.paste(f, (x, max_h - f.size[1]), f)
        x += f.size[0] + 4

    draw = ImageDraw.Draw(strip)
    draw.text((2, max_h + 4), f"Band {band_idx}: {label} ({len(sprites)} sprites)", fill=(200,200,200))
    path = OUT / out_name
    strip.save(str(path))
    print(f"  Saved: {path.name}  ({len(sprites)} sprites, {y2-y1}px tall)")

# ── Goku (Yaniv) ─────────────────────────────────────────────────────────────
print("\n-- Goku (Yaniv) bands --")
goku_path = INS / "Arcade - Dragon Ball Z - Fighters - Goku.png"
goku_img  = Image.open(goku_path)
print("  Removing background...")
goku_t    = remove_bg(goku_img, 28)
goku_a    = np.array(goku_t)[:, :, 3]
goku_bands = find_sprite_rows(goku_a)

candidates = {
    0:  "idle",
    2:  "walk",
    3:  "attack",
    4:  "special",
    5:  "hit",
    6:  "dash",
    35: "victory",
    38: "death",
}
for b, name in candidates.items():
    save_band_preview(goku_img, goku_t, goku_a, goku_bands, b, name,
                      f"goku_band{b:02d}_{name}.png", YANIV_RULES)

# ── Broly (Or) ───────────────────────────────────────────────────────────────
print("\n-- Broly (Or) bands --")
broly_path = INS / "DS _ DSi - Dragon Ball Z_ Supersonic Warriors 2 - Fighters - Broly.png"
broly_img  = Image.open(broly_path)
print("  Removing background...")
broly_t    = remove_bg(broly_img, 28)
broly_a    = np.array(broly_t)[:, :, 3]
broly_bands = find_sprite_rows(broly_a)

candidates_b = {
    1:  "idle",
    3:  "walk",
    5:  "attack_a",
    6:  "attack_b",
    14: "attack_c",
    10: "hit",
    39: "special_a",
    40: "special_b",
    70: "victory",
    77: "death",
    7:  "dash",
}
for b, name in candidates_b.items():
    save_band_preview(broly_img, broly_t, broly_a, broly_bands, b, name,
                      f"broly_band{b:02d}_{name}.png", OR_RULES)

print("\nDone. Check preview_bands/ folder.")
