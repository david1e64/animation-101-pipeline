"""
Generates OR idle sprite sheet.
96x96 per frame · 8 frames · RGBA PNG
Output -> characters/or/sheets/sheet.png

Or: Special Lieutenant / Legal Powers
- Real likeness: short buzz hair, prominent beard, stocky/broad build, longer oval face
- Costume: dark charcoal suit, rolled sleeves, loosened tie — combat-ready legal authority
"""
from PIL import Image, ImageDraw
from pathlib import Path

# ── Palette ───────────────────────────────────────────────────────────────────
O    = (13,  10,   8)   # outline
SK   = (215, 168, 118)  # skin — warm Mediterranean (slightly lighter than Yaniv)
SK2  = (175, 130,  82)  # skin shadow
SKH  = (238, 195, 150)  # skin highlight
HR   = (22,  14,   6)   # hair — near black buzz
BD   = (42,  26,  12)   # beard stubble
BD2  = (28,  16,   6)   # beard shadow (dense areas)
SU   = (52,  58,  68)   # suit charcoal base
SU2  = (35,  40,  48)   # suit shadow
SU3  = (72,  80,  94)   # suit highlight (lapel catch light)
SH   = (215, 218, 222)  # shirt white (collar + cuffs)
SH2  = (185, 188, 192)  # shirt shadow
TI   = (88,  18,  18)   # tie — dark red (authority)
TI2  = (55,  10,  10)   # tie shadow
SHO  = (24,  18,  10)   # shoes / very dark
EY   = (48,  30,  12)   # eye dark brown

W, H = 96, 96


def draw_frame(dy: int = 0) -> Image.Image:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def r(x1, y1, x2, y2, fill=None, ol=None):
        kw = {}
        if fill is not None: kw["fill"]    = fill
        if ol   is not None: kw["outline"] = ol
        d.rectangle([x1, y1+dy, x2, y2+dy], **kw)

    def p(pts, fill=None, ol=None):
        pts2 = [(x, y+dy) for x, y in pts]
        kw = {}
        if fill is not None: kw["fill"]    = fill
        if ol   is not None: kw["outline"] = ol
        d.polygon(pts2, **kw)

    def el(x1, y1, x2, y2, fill=None, ol=None):
        kw = {}
        if fill is not None: kw["fill"]    = fill
        if ol   is not None: kw["outline"] = ol
        d.ellipse([x1, y1+dy, x2, y2+dy], **kw)

    def ln(x1, y1, x2, y2, fill, w=1):
        d.line([(x1, y1+dy), (x2, y2+dy)], fill=fill, width=w)

    def pt(x, y, fill):
        d.point((x, y+dy), fill=fill)

    # ── SHOES ─────────────────────────────────────────────────────────────────
    # Dress shoes — pointed, formal
    p([(30,83),(47,83),(49,90),(28,90)], SHO, O)
    r(30, 83, 38, 85, SU2)          # trouser cuff overlap
    r(27, 89, 50, 90, O)            # thick sole

    p([(49,83),(66,83),(68,90),(47,90)], SHO, O)
    r(58, 83, 66, 85, SU2)
    r(46, 89, 69, 90, O)

    # ── TROUSERS — dark, formal ────────────────────────────────────────────────
    # Left leg
    p([(31,70),(47,70),(49,83),(30,83)], SU2, O)
    r(31, 70, 32, 83, SU)           # left highlight edge (crease)
    # Trouser crease line
    ln(39, 70, 40, 83, SU3)

    # Right leg
    p([(49,70),(65,70),(66,83),(48,83)], SU2, O)
    r(64, 70, 65, 83, SU)
    ln(56, 70, 57, 83, SU3)

    # ── THIGHS ────────────────────────────────────────────────────────────────
    p([(29,60),(49,60),(47,70),(31,70)], SU, O)
    r(29, 60, 31, 70, SU2)
    r(46, 60, 49, 70, SU3)

    p([(47,60),(67,60),(65,70),(49,70)], SU, O)
    r(65, 60, 67, 70, SU2)
    r(47, 60, 50, 70, SU3)

    # ── WAISTBAND ─────────────────────────────────────────────────────────────
    r(29, 57, 67, 61, SU2, O)
    # Belt hidden under jacket — just a thin dark line

    # ── JACKET / TORSO — stockier than Yaniv, wider shoulders ─────────────────
    # Or is broader — 44px wide at shoulders vs Yaniv's 40px
    p([
        (26, 33), (70, 33),   # wide shoulders
        (68, 58), (28, 58)    # waist
    ], SU, O)

    # Jacket left panel (darker — shadow side)
    p([
        (26, 33), (47, 33),
        (46, 58), (28, 58)
    ], SU2)

    # Lapels — charcoal suit lapels with shirt/tie visible in V
    # Left lapel
    p([(40, 33), (48, 33), (46, 48), (38, 44)], SU3, O)
    # Right lapel
    p([(48, 33), (56, 33), (58, 44), (50, 48)], SU, O)

    # Shirt (white) visible in V-neck gap
    p([(43, 33), (53, 33), (50, 48), (46, 48)], SH)

    # Shirt shadow at collar gap
    p([(45, 33), (51, 33), (49, 45), (47, 45)], SH2)

    # Tie — dark red, hangs in centre
    p([(46, 35), (50, 35), (51, 54), (45, 54)], TI, O)
    p([(47, 35), (49, 35), (50, 50), (46, 50)], TI2)  # shadow left
    # Tie knot
    r(45, 33, 51, 36, TI, O)

    # Jacket breast pocket (left panel)
    r(29, 38, 37, 42, SU3, O)
    ln(30, 39, 36, 39, SH)          # pocket square white

    # Jacket buttons (barely visible, dark on dark)
    pt(48, 50, SU3); pt(48, 53, SU3)

    # Shoulder seam lines
    ln(26, 35, 34, 35, SU3)
    ln(62, 35, 70, 35, SU3)

    # Re-draw jacket outline
    p([
        (26, 33), (70, 33),
        (68, 58), (28, 58)
    ], ol=O)

    # ── ARMS — rolled sleeves (combat ready) ──────────────────────────────────
    # Or's arms are crossed in the photo — in game: hanging relaxed but stocky

    # Left upper arm (jacket sleeve)
    p([(18, 35), (29, 35), (28, 55), (19, 55)], SU, O)
    r(18, 35, 19, 55, SU2)
    r(27, 35, 29, 55, SU3)

    # Left sleeve cuff / rolled — shirt visible at forearm
    r(18, 53, 29, 57, SH, O)        # shirt cuff band

    # Left forearm — skin visible (rolled sleeve)
    p([(19, 56), (29, 56), (28, 70), (20, 70)], SK, O)
    r(19, 56, 20, 70, SK2)          # shadow left
    r(27, 56, 28, 70, SKH)          # highlight right

    # Left hand
    p([(19, 69), (29, 69), (28, 77), (20, 77)], SK, O)
    ln(20, 70, 28, 70, SK2)
    for i in range(3): pt(21 + i*3, 73, SK2)

    # Right upper arm (jacket sleeve)
    p([(67, 35), (78, 35), (77, 55), (68, 55)], SU, O)
    r(76, 35, 78, 55, SU2)
    r(67, 35, 69, 55, SU3)

    # Right sleeve cuff
    r(67, 53, 78, 57, SH, O)

    # Right forearm — skin visible
    p([(67, 56), (77, 56), (76, 70), (68, 70)], SK, O)
    r(75, 56, 77, 70, SK2)
    r(67, 56, 69, 70, SKH)

    # Right hand
    p([(67, 69), (77, 69), (76, 77), (68, 77)], SK, O)
    ln(68, 70, 76, 70, SK2)
    for i in range(3): pt(69 + i*3, 73, SK2)

    # ── NECK ──────────────────────────────────────────────────────────────────
    # Or has a stockier neck — slightly wider
    r(42, 27, 54, 34, SK, O)
    r(42, 27, 43, 34, SK2)
    r(53, 27, 54, 34, SKH)

    # Shirt collar (white, formal)
    p([(28, 33), (42, 28), (42, 34), (28, 37)], SH, O)
    p([(54, 28), (68, 33), (68, 37), (54, 34)], SH, O)
    # Collar shadow
    r(29, 34, 38, 37, SH2)
    r(58, 34, 67, 37, SH2)

    # ── HEAD ──────────────────────────────────────────────────────────────────
    # Or: longer oval face, more angular jaw, prominent nose, short buzz hair + beard

    # Buzz cut — very short, tight to skull, near-black
    el(35,  6, 61, 25, HR)          # hair cap (thin — buzz cut)
    r(35, 14, 37, 28, HR)           # left side (shaved very close)
    r(59, 14, 61, 28, HR)           # right side
    r(36,  6, 60, 14, HR)           # top — flat, no volume

    # Hair highlight — barely any (buzz cut has minimal sheen)
    ln(40,  7, 56,  8, BD)          # very faint, darker than hair (keeps it flat)

    # Face — longer oval, angular jaw (Or's face shape)
    el(36, 12, 60, 40, SK)

    # Cheek shading — less full than Yaniv, more structured
    el(54, 20, 62, 38, SK2)
    r(56, 20, 59, 36, SK2)

    # Jaw definition — more angular
    r(38, 36, 58, 40, SK2)
    pt(38, 36, SK2); pt(39, 37, SK2)
    pt(57, 36, SK2); pt(58, 37, SK2)

    # Forehead highlight
    r(42, 13, 54, 18, SKH)

    # Ears
    el(32, 22, 37, 30, SK,  O)
    el(59, 22, 64, 30, SK2, O)
    pt(33, 26, SK2); pt(62, 26, SK2)

    # ── BEARD / STUBBLE — Or's signature feature ──────────────────────────────
    # Dense stubble on chin and cheeks — stippled pattern
    # Chin beard (densest)
    r(40, 33, 56, 40, BD2)          # beard base block on chin
    # Soften top edge of beard into skin
    ln(40, 33, 56, 33, SK2)         # transition row
    # Cheek stubble (lighter, scattered)
    for bx, by in [
        (38,29),(40,29),(42,29),(44,29),(46,29),
        (50,29),(52,29),(54,29),(56,29),
        (37,31),(39,31),(41,31),(43,31),(45,31),
        (49,31),(51,31),(53,31),(55,31),(57,31),
        (38,33),(40,33),(42,33),
        (54,33),(56,33),(58,33),
    ]:
        pt(bx, by, BD)
    # Moustache above lip
    ln(43, 31, 53, 31, BD2)
    ln(44, 30, 52, 30, BD)
    # Beard outline softener
    el(36, 28, 60, 42, ol=O)        # jawline outline (over beard)

    # ── FACE FEATURES ─────────────────────────────────────────────────────────
    # Eyebrows — dark, straight, relatively thick
    ln(38, 18, 47, 17, HR, 2)
    ln(49, 17, 58, 18, HR, 2)

    # Left eye
    r(38, 20, 48, 27, SK2)
    r(39, 21, 47, 27, O)
    r(39, 21, 47, 26, (255,255,255))
    r(40, 22, 46, 26, EY)
    r(40, 22, 43, 25, O)            # pupil
    pt(44, 22, (255,255,255))       # catchlight
    ln(39, 21, 47, 21, O, 2)        # thick upper lid

    # Right eye
    r(48, 20, 58, 27, SK2)
    r(49, 21, 57, 27, O)
    r(49, 21, 57, 26, (255,255,255))
    r(50, 22, 56, 26, EY)
    r(54, 22, 56, 25, O)
    pt(51, 22, (255,255,255))
    ln(49, 21, 57, 21, O, 2)

    # Nose — wider, more prominent (Or's distinctive nose)
    ln(46, 26, 50, 29, SK2)         # bridge shadow
    pt(44, 30, SK2); pt(45, 30, SK2)  # left nostril
    pt(51, 30, SK2); pt(52, 30, SK2)  # right nostril
    r(44, 29, 52, 31, SK2)          # nose base width

    # Mouth — relaxed, slight confident smile
    ln(43, 33, 53, 33, SK2)
    pt(43, 32, O); pt(53, 32, O)
    # Smile corners (confidence)
    pt(43, 33, SK2); pt(53, 33, SK2)

    # ── HEAD OUTLINES ─────────────────────────────────────────────────────────
    el(36, 12, 60, 40, ol=O)        # face outline
    el(35,  6, 61, 25, ol=O)        # hair cap outline
    ln(35, 18, 35, 26, O)           # left sideburn
    ln(61, 18, 61, 26, O)           # right sideburn
    ln(36,  6, 60,  6, O)           # flat top of buzz cut

    return img


# ── Breathing cycle ───────────────────────────────────────────────────────────
BREATH = [0, -1, -1, -1, 0, 1, 1, 1]
FRAMES = 8

sheet = Image.new("RGBA", (W * FRAMES, H), (0, 0, 0, 0))
for i, dy in enumerate(BREATH):
    frame = draw_frame(dy)
    sheet.paste(frame, (i * W, 0))

out = Path(__file__).parent.parent / "characters" / "or" / "sheets" / "sheet.png"
out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(str(out))
print(f"Saved: {out}")
print(f"Sheet: {W*FRAMES}x{H}px — {FRAMES} frames x {W}x{H}")
