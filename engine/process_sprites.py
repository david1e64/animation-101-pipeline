"""
Sprite sheet processor.

Takes DBZ game sprite sheets, removes background, extracts animation rows,
applies character palette swap, scales to engine format.

Outputs:
  characters/yaniv/sheets/sheet.png  (from Goku arcade sheet)
  characters/or/sheets/sheet.png     (from Broly DS sheet)
"""
from PIL import Image
import numpy as np
from pathlib import Path

ROOT = Path(__file__).parent.parent
INS  = ROOT / "assets" / "ins"


# ── Background removal ────────────────────────────────────────────────────────

def remove_bg(img: Image.Image, tolerance: int = 30) -> Image.Image:
    """
    Flood-fill from every edge pixel to find background, then erase it.
    Handles sheets with multiple background colours (e.g. teal body + white cell borders).
    """
    from collections import deque

    rgba = img.convert("RGBA")
    arr  = np.array(rgba, dtype=np.uint8)
    h, w = arr.shape[:2]
    visited = np.zeros((h, w), dtype=bool)
    transparent = np.zeros((h, w), dtype=bool)

    def color_close(y, x, ref):
        d = arr[y, x, :3].astype(int) - ref
        return float(np.sqrt((d**2).sum())) < tolerance

    # Seed queue with all edge pixels
    queue = deque()
    for x in range(w):
        queue.append((0, x));     queue.append((h-1, x))
    for y in range(1, h-1):
        queue.append((y, 0));     queue.append((y, w-1))

    while queue:
        y, x = queue.popleft()
        if visited[y, x]:
            continue
        visited[y, x] = True
        ref = arr[y, x, :3].astype(int)

        # Expand to neighbours that are close in colour
        for dy, dx in ((-1,0),(1,0),(0,-1),(0,1)):
            ny, nx = y+dy, x+dx
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx]:
                if color_close(ny, nx, ref):
                    queue.append((ny, nx))
                    transparent[ny, nx] = True

        transparent[y, x] = True

    arr[transparent, 3] = 0

    # Second pass: remove any near-white pixels that are in still-transparent
    # neighbour regions (white cell borders in DS-style sheets)
    white_mask = (
        (arr[:,:,0].astype(int) > 200) &
        (arr[:,:,1].astype(int) > 200) &
        (arr[:,:,2].astype(int) > 200) &
        (arr[:,:,3] > 0)
    )
    # Only remove white pixels that are adjacent to already-transparent pixels
    already_transparent = (arr[:,:,3] == 0)
    from scipy.ndimage import binary_dilation
    near_transparent = binary_dilation(already_transparent, iterations=6)
    arr[white_mask & near_transparent, 3] = 0

    # Third pass: also catch near-white adjacent to NEW transparent pixels
    already_transparent2 = (arr[:,:,3] == 0)
    near_transparent2 = binary_dilation(already_transparent2, iterations=4)
    arr[white_mask & near_transparent2, 3] = 0

    n = (arr[:,:,3] == 0).sum()
    print(f"  removed {n:,} background pixels ({n*100//(h*w)}% of image)")
    return Image.fromarray(arr)


# ── Sprite boundary detection ─────────────────────────────────────────────────

def find_sprite_rows(alpha: np.ndarray, min_height: int = 6,
                     gap_tolerance: int = 3) -> list[tuple[int, int]]:
    """Return (y_start, y_end) for each horizontal band containing sprites."""
    has_content = alpha.max(axis=1) > 0
    rows, in_s, start = [], False, 0

    for y, c in enumerate(has_content):
        if c and not in_s:
            start, in_s = y, True
        elif not c and in_s:
            if y - start >= min_height:
                rows.append((start, y))
            in_s = False
    if in_s:
        rows.append((start, len(has_content)))

    # Merge bands separated by tiny gaps
    merged: list[list[int]] = []
    for a, b in rows:
        if merged and a - merged[-1][1] <= gap_tolerance:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    return [(a, b) for a, b in merged]


def find_sprites_in_band(alpha: np.ndarray, y1: int, y2: int,
                          min_width: int = 4) -> list[tuple[int, int, int, int]]:
    """Return (x1, y1, x2, y2) bounding boxes of sprites in a horizontal band."""
    strip = alpha[y1:y2, :]
    has_content = strip.max(axis=0) > 0
    sprites, in_s, start = [], False, 0

    for x, c in enumerate(has_content):
        if c and not in_s:
            start, in_s = x, True
        elif not c and in_s:
            if x - start >= min_width:
                sprites.append((start, y1, x, y2))
            in_s = False
    if in_s:
        sprites.append((start, y1, len(has_content), y2))
    return sprites


# ── Palette swap (HSV-zone based) ─────────────────────────────────────────────

def rgb_to_hsv(r, g, b):
    r, g, b = r/255, g/255, b/255
    mx, mn = max(r,g,b), min(r,g,b)
    d = mx - mn
    h = 0
    if d:
        if mx == r:   h = (60 * ((g-b)/d) + 360) % 360
        elif mx == g: h = (60 * ((b-r)/d) + 120)
        else:         h =  60 * ((r-g)/d) + 240
    s = 0 if mx == 0 else d/mx
    return h, s, mx   # h: 0-360, s: 0-1, v: 0-1


def palette_swap(img: Image.Image, rules: list[dict]) -> Image.Image:
    """Vectorised HSV palette swap using numpy — fast on large sheets."""
    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    out = arr.copy()

    r, g, b = arr[:,:,0]/255, arr[:,:,1]/255, arr[:,:,2]/255
    alpha    = arr[:,:,3]

    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    d  = mx - mn

    # Hue
    h = np.zeros_like(mx)
    mask_r = (mx == r) & (d > 0)
    mask_g = (mx == g) & (d > 0)
    mask_b = (mx == b) & (d > 0)
    h[mask_r] = (60 * ((g[mask_r] - b[mask_r]) / d[mask_r]) + 360) % 360
    h[mask_g] = (60 * ((b[mask_g] - r[mask_g]) / d[mask_g]) + 120)
    h[mask_b] = (60 * ((r[mask_b] - g[mask_b]) / d[mask_b]) + 240)

    # Saturation + value
    s = np.where(mx > 0, d / mx, 0)
    v = mx

    visible = alpha > 0

    for rule in rules:
        h_lo, h_hi = rule["h_range"]
        if h_lo <= h_hi:
            in_h = (h >= h_lo) & (h <= h_hi)
        else:                              # wraps around 360 (e.g. red: 350-20)
            in_h = (h >= h_lo) | (h <= h_hi)

        mask = (visible & in_h
                & (s >= rule.get("s_min", 0))
                & (v >= rule.get("v_min", 0))
                & (v <= rule.get("v_max", 1.0)))

        if not mask.any():
            continue

        tr, tg, tb = rule["target"]
        v_ref = rule.get("v_ref", 0.55)
        lf = np.clip(v[mask] / max(v_ref, 0.01), 0.4, 1.8)

        out[mask, 0] = np.clip(tr * lf, 0, 255)
        out[mask, 1] = np.clip(tg * lf, 0, 255)
        out[mask, 2] = np.clip(tb * lf, 0, 255)

    return Image.fromarray(out.astype(np.uint8))


# ── Frame extraction + scaling ────────────────────────────────────────────────

def strip_near_white(img: Image.Image, threshold: int = 210) -> Image.Image:
    """Make any near-white/light-grey pixels transparent (background remnants)."""
    arr = np.array(img.convert("RGBA"), dtype=np.uint8)
    mask = (
        (arr[:,:,0].astype(int) >= threshold) &
        (arr[:,:,1].astype(int) >= threshold) &
        (arr[:,:,2].astype(int) >= threshold) &
        (arr[:,:,3] > 0)
    )
    arr[mask, 3] = 0
    return Image.fromarray(arr)


def extract_and_scale(transparent: Image.Image, boxes: list,
                       target_w: int, target_h: int) -> list[Image.Image]:
    frames = []
    for x1, y1, x2, y2 in boxes:
        sprite = transparent.crop((x1, y1, x2, y2))
        # Remove any remaining near-white background remnants
        sprite = strip_near_white(sprite, threshold=235)
        sw, sh = sprite.size
        scale  = min((target_w - 4) / sw, (target_h - 4) / sh)
        nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
        sprite = sprite.resize((nw, nh), Image.NEAREST)

        frame = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
        px = (target_w - nw) // 2
        py = target_h - nh - 2
        frame.paste(sprite, (px, py), sprite)
        frames.append(frame)
    return frames


def build_sheet(frames: list[Image.Image], frame_w: int,
                frame_h: int) -> Image.Image:
    sheet = Image.new("RGBA", (frame_w * len(frames), frame_h), (0,0,0,0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * frame_w, 0))
    return sheet


# ── Character configs ─────────────────────────────────────────────────────────

# Yaniv — based on Goku (arcade DBZ)
# Swap Goku's orange gi → IDF olive, blue undershirt → tactical dark
YANIV_RULES = [
    # Orange gi / belt / wristbands → IDF olive
    {"h_range": (15, 45),  "s_min": 0.35, "v_min": 0.35, "v_max": 1.0,
     "target": (88, 105, 52),  "v_ref": 0.60},
    # Yellow/gold accents → olive highlight
    {"h_range": (40, 65),  "s_min": 0.40, "v_min": 0.50, "v_max": 1.0,
     "target": (118, 135, 72), "v_ref": 0.75},
    # Blue undershirt / shoes → tactical dark
    {"h_range": (195, 265), "s_min": 0.25, "v_min": 0.15, "v_max": 1.0,
     "target": (38, 42, 30),  "v_ref": 0.40},
    # Skin tones (warm, low-sat) → Yaniv's warm Mediterranean
    {"h_range": (10, 30),  "s_min": 0.15, "v_min": 0.55, "v_max": 0.95,
     "target": (218, 170, 122), "v_ref": 0.78},
]

# Or — based on Broly (DS Supersonic Warriors 2)
# Idle row: red wrap/skirt, gold wristbands, green hair, tan skin
# Swap → dark charcoal suit jacket, white shirt, dark red tie, Or's skin
OR_RULES = [
    # Red skirt/wrap → IDF olive-green uniform (legal/officer vibe, warm contrast to blue arena)
    {"h_range": (350, 25),  "s_min": 0.35, "v_min": 0.25, "v_max": 1.0,
     "target": (96, 115, 58),  "v_ref": 0.50},
    # Gold/yellow wristbands/accents → tan/khaki belt detail
    {"h_range": (35, 65),   "s_min": 0.35, "v_min": 0.45, "v_max": 1.0,
     "target": (188, 168, 100), "v_ref": 0.75},
    # Green hair → dark brown hair
    {"h_range": (80, 160),  "s_min": 0.25, "v_min": 0.20, "v_max": 1.0,
     "target": (40, 25, 10),  "v_ref": 0.45},
    # Purple / dark cape → deep olive shadow
    {"h_range": (250, 310), "s_min": 0.15, "v_min": 0.10, "v_max": 1.0,
     "target": (60, 72, 32),  "v_ref": 0.40},
    # Skin → Or's warm Mediterranean skin
    {"h_range": (10, 35),   "s_min": 0.15, "v_min": 0.50, "v_max": 0.95,
     "target": (215, 168, 118), "v_ref": 0.76},
]


# ── Main ──────────────────────────────────────────────────────────────────────

def process(source_path: Path, char_name: str, swap_rules: list,
            target_size: int = 96, idle_row: int = 0,
            max_idle_frames: int = 8) -> Path:

    print(f"\n-- Processing {char_name} from {source_path.name} --")
    img = Image.open(source_path)
    print(f"  source size: {img.size[0]}x{img.size[1]}px")

    print("  removing background...")
    transparent = remove_bg(img, tolerance=28)

    alpha = np.array(transparent)[:, :, 3]
    bands = find_sprite_rows(alpha)
    print(f"  found {len(bands)} animation bands")

    if idle_row >= len(bands):
        print(f"  WARNING: idle_row={idle_row} out of range, using row 0")
        idle_row = 0

    y1, y2 = bands[idle_row]
    print(f"  using band {idle_row}: rows {y1}–{y2} ({y2-y1}px tall)")

    boxes = find_sprites_in_band(alpha, y1, y2)
    print(f"  found {len(boxes)} sprites in idle band")

    # Trim to max_idle_frames
    boxes = boxes[:max_idle_frames]
    if len(boxes) < 2:
        print("  ERROR: could not find enough sprites — check idle_row index")
        return None

    print(f"  applying palette swap ({len(swap_rules)} rules)...")
    swapped = palette_swap(transparent, swap_rules)

    print(f"  scaling to {target_size}x{target_size}...")
    frames = extract_and_scale(swapped, boxes, target_size, target_size)

    sheet = build_sheet(frames, target_size, target_size)
    out   = ROOT / "characters" / char_name / "sheets" / "sheet.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(str(out))
    print(f"  saved: {out}  ({sheet.width}x{sheet.height}px, {len(frames)} frames)")
    return out


if __name__ == "__main__":
    # Analyse all available source sheets first
    print("Analysing source sheets...")
    for f in INS.glob("*.png"):
        img = Image.open(f)
        alpha = np.array(remove_bg(img, 28))[:,:,3]
        bands = find_sprite_rows(alpha)
        print(f"  {f.name}: {img.size[0]}x{img.size[1]}px — {len(bands)} bands")

    print()

    # Process Yaniv (Goku arcade sheet, idle = first large band)
    goku_sheet = INS / "Arcade - Dragon Ball Z - Fighters - Goku.png"
    process(goku_sheet, "yaniv", YANIV_RULES,
            target_size=96, idle_row=0, max_idle_frames=8)

    # Process Or (Broly DS sheet)
    broly_sheet = INS / "DS _ DSi - Dragon Ball Z_ Supersonic Warriors 2 - Fighters - Broly.png"
    process(broly_sheet, "or", OR_RULES,
            target_size=96, idle_row=1, max_idle_frames=8)

    print("\nDone. Run: python engine/main.py")
