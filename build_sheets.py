"""
Build full multi-row sprite sheets for Yaniv and Or.
Row order: idle, walk, attack, hit, special, victory, death, dash
Each frame: 96x96px target size.
"""
import sys, json
sys.path.insert(0, 'engine')
from process_sprites import (remove_bg, find_sprite_rows, find_sprites_in_band,
                              palette_swap, strip_near_white, extract_and_scale,
                              build_sheet, YANIV_RULES, OR_RULES)
from PIL import Image
import numpy as np
from pathlib import Path

ROOT = Path(__file__).parent
INS  = ROOT / "assets" / "ins"
TARGET = 96

ANIM_NAMES = ["idle", "walk", "attack", "hit", "special", "victory", "death", "dash"]

# ── Band configs ──────────────────────────────────────────────────────────────

YANIV_BANDS = {
    #  name       band  max_frames  fps
    "idle":    (0,   8,  8),
    "walk":    (2,   8, 12),
    "attack":  (3,   8, 14),
    "hit":     (5,   4, 12),
    "special": (4,  10, 14),
    "victory": (38,  8,  8),
    "death":   (35,  8, 10),
    "dash":    (6,   6, 18),
}

OR_BANDS = {
    "idle":    (1,   7,  8),
    "walk":    (3,   8, 12),
    "attack":  (14,  8, 14),
    "hit":     (10,  5, 12),
    "special": (39,  8, 14),
    "victory": (70,  6,  8),
    "death":   (40,  8, 10),
    "dash":    (7,   5, 18),
}


def build_character_sheet(source_path: Path, char_name: str,
                           band_config: dict, swap_rules: list,
                           tolerance: int = 28) -> dict:
    print(f"\n== Building {char_name} from {source_path.name} ==")
    img = Image.open(source_path)

    print("  Removing background...")
    transparent = remove_bg(img, tolerance)
    swapped     = palette_swap(transparent, swap_rules)

    alpha  = np.array(transparent)[:, :, 3]
    bands  = find_sprite_rows(alpha)
    print(f"  Found {len(bands)} bands")

    rows   = []       # list of (anim_name, sheet_row, PIL.Image strip)
    config_anims = {}

    for row_idx, anim_name in enumerate(ANIM_NAMES):
        band_idx, max_frames, fps = band_config[anim_name]

        if band_idx >= len(bands):
            print(f"  [{anim_name}] band {band_idx} out of range — skipping")
            continue

        y1, y2 = bands[band_idx]
        boxes  = find_sprites_in_band(alpha, y1, y2)
        boxes  = boxes[:max_frames]

        if not boxes:
            print(f"  [{anim_name}] no sprites found in band {band_idx} — skipping")
            continue

        frames = extract_and_scale(swapped, boxes, TARGET, TARGET)
        strip  = build_sheet(frames, TARGET, TARGET)
        rows.append((anim_name, row_idx, strip, len(frames)))
        config_anims[anim_name] = {"row": row_idx, "frames": len(frames), "fps": fps}
        print(f"  [{anim_name}] band {band_idx}  {len(frames)} frames  {y2-y1}px tall")

    # Stack rows vertically
    total_h = len(rows) * TARGET
    max_w   = max(r[2].width for r in rows)
    sheet   = Image.new("RGBA", (max_w, total_h), (0, 0, 0, 0))
    for (anim_name, row_idx, strip, nf) in rows:
        sheet.paste(strip, (0, row_idx * TARGET))

    out_dir = ROOT / "characters" / char_name / "sheets"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "sheet.png"
    sheet.save(str(out_path))
    print(f"  Saved: {out_path}  ({sheet.width}x{sheet.height}px)")

    return config_anims


def update_config(char_name: str, anim_config: dict):
    cfg_path = ROOT / "characters" / char_name / "config.json"
    with open(cfg_path) as f:
        cfg = json.load(f)
    cfg["animations"] = anim_config
    with open(cfg_path, "w") as f:
        json.dump(cfg, f, indent=2)
    print(f"  Config updated: {cfg_path}")


# ── Run ───────────────────────────────────────────────────────────────────────

goku_path  = INS / "Arcade - Dragon Ball Z - Fighters - Goku.png"
broly_path = INS / "DS _ DSi - Dragon Ball Z_ Supersonic Warriors 2 - Fighters - Broly.png"

yaniv_anims = build_character_sheet(goku_path,  "yaniv", YANIV_BANDS, YANIV_RULES)
update_config("yaniv", yaniv_anims)

or_anims    = build_character_sheet(broly_path, "or",    OR_BANDS,    OR_RULES)
update_config("or", or_anims)

print("\nDone. Run test_run.py to preview in the game.")
