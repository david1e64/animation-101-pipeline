"""
YANIV - Complete sprite sheet generator
Rows:
  Row 0: idle   (8 frames)
  Row 1: walk   (8 frames — placeholder)
  Row 2: attack (10 frames)  ← Hyourinjutsu quality: anticipation → smear → contact → follow-through
Sheet: 960 × 288px
"""
from PIL import Image, ImageDraw
from pathlib import Path

# ── Palette ───────────────────────────────────────────────────────────────────
O   = (13,  10,   8)
SK  = (218, 170, 122)
SK2 = (180, 132,  85)
SKH = (240, 200, 158)
HR  = (28,  18,   8)
HR2 = (58,  40,  18)
HR3 = (42,  28,  12)
IV  = (88,  105, 52)
IV2 = (118, 135, 72)
IV3 = (55,  66,  32)
TC  = (38,  42,  30)
TC2 = (22,  26,  16)
WB  = (145, 118, 68)
EY  = (52,  35,  18)
EY2 = (75,  52,  25)
BT  = (35,  25,  14)
SMR = (72,  88,  42)   # smear tint (lighter olive for speed blur)

W, H = 96, 96


# ── Draw helpers ──────────────────────────────────────────────────────────────
def make_draw(img):
    d = ImageDraw.Draw(img)

    def r(x1, y1, x2, y2, fill=None, ol=None):
        kw = {}
        if fill is not None: kw["fill"]    = fill
        if ol   is not None: kw["outline"] = ol
        d.rectangle([x1, y1, x2, y2], **kw)

    def p(pts, fill=None, ol=None):
        kw = {}
        if fill is not None: kw["fill"]    = fill
        if ol   is not None: kw["outline"] = ol
        d.polygon(pts, **kw)

    def el(x1, y1, x2, y2, fill=None, ol=None):
        kw = {}
        if fill is not None: kw["fill"]    = fill
        if ol   is not None: kw["outline"] = ol
        d.ellipse([x1, y1, x2, y2], **kw)

    def ln(x1, y1, x2, y2, fill, w=1):
        d.line([(x1, y1), (x2, y2)], fill=fill, width=w)

    def pt(x, y, fill):
        d.point((x, y), fill=fill)

    return d, r, p, el, ln, pt


# ── Body parts (y offset passed explicitly) ───────────────────────────────────

def draw_lower_body(r, p, dy=0):
    """Boots, shins, thighs — static during all animations."""
    # Boots
    p([(31,82+dy),(47,82+dy),(48,89+dy),(30,89+dy)], BT, O)
    r(31, 82+dy, 37, 84+dy, IV3)
    r(29, 88+dy, 49, 89+dy, O)
    p([(49,82+dy),(65,82+dy),(66,89+dy),(48,89+dy)], BT, O)
    r(59, 82+dy, 65, 84+dy, IV3)
    r(47, 88+dy, 67, 89+dy, O)

    # Shins
    p([(32,70+dy),(46,70+dy),(47,82+dy),(31,82+dy)], IV, O)
    r(32, 70+dy, 33, 82+dy, IV3)
    r(44, 70+dy, 46, 82+dy, IV2)
    p([(50,70+dy),(64,70+dy),(65,82+dy),(49,82+dy)], IV, O)
    r(62, 70+dy, 64, 82+dy, IV3)
    r(50, 70+dy, 52, 82+dy, IV2)

    # Thighs
    p([(30,60+dy),(48,60+dy),(46,70+dy),(32,70+dy)], IV, O)
    r(30, 60+dy, 32, 70+dy, IV3)
    r(44, 60+dy, 47, 70+dy, IV2)
    p([(48,60+dy),(66,60+dy),(64,70+dy),(50,70+dy)], IV, O)
    r(64, 60+dy, 66, 70+dy, IV3)
    r(48, 60+dy, 51, 70+dy, IV2)

    # Belt
    r(30, 57+dy, 66, 61+dy, TC2, O)
    r(43, 58+dy, 53, 60+dy, WB, O)
    p([(31,57+dy),(37,57+dy),(37,61+dy),(31,61+dy)], TC, O)
    p([(59,57+dy),(65,57+dy),(65,61+dy),(59,61+dy)], TC, O)


def draw_torso(r, p, ln, pt, dy=0, lean=0):
    """
    Torso + vest + pouches.
    lean: pixels the top of the torso shifts right (positive = leans into punch)
    """
    sl = lean  # shoulder lean offset

    # Base shirt (olive, peeking at sides)
    p([(28+sl,33+dy),(68+sl,33+dy),(66,58+dy),(30,58+dy)], IV)

    # Tactical vest
    p([(30+sl,35+dy),(66+sl,35+dy),(64,57+dy),(32,57+dy)], TC)

    # Left panel darker
    p([(30+sl,35+dy),(48+sl,35+dy),(47,57+dy),(32,57+dy)], TC2)
    ln(48+sl, 35+dy, 47, 57+dy, TC2)

    # Webbing strap
    for i in range(24):
        px = 31+sl + i
        py = 36+dy + i
        if 30 <= px <= 68 and 35+dy <= py <= 57+dy:
            pt(px, py, WB)
            if py+1 <= 57+dy:
                pt(px, py+1, WB)

    # Pouches
    r(33+sl, 39+dy, 44+sl, 51+dy, TC2, O)
    ln(33+sl, 40+dy, 44+sl, 40+dy, TC)
    ln(38+sl, 39+dy, 38+sl, 51+dy, TC)
    r(52, 39+dy, 63, 51+dy, TC2, O)
    ln(52, 40+dy, 63, 40+dy, TC)
    ln(57, 39+dy, 57, 51+dy, TC)

    # Shoulder epaulettes
    r(28+sl, 33+dy, 38+sl, 38+dy, IV2, O)
    r(58, 33+dy, 68, 38+dy, IV2, O)

    # Outer outline
    p([(28+sl,33+dy),(68+sl,33+dy),(66,58+dy),(30,58+dy)], ol=O)


def draw_idle_arms(r, p, el, ln, pt, dy=0):
    """Both arms in relaxed idle hang."""
    # Left upper arm
    p([(19,37+dy),(30,37+dy),(29,56+dy),(20,56+dy)], IV, O)
    r(19, 37+dy, 20, 56+dy, IV3)
    r(28, 37+dy, 30, 56+dy, IV2)
    el(19, 54+dy, 31, 62+dy, IV2, O)
    p([(20,60+dy),(30,60+dy),(29,73+dy),(21,73+dy)], IV3, O)
    p([(20,72+dy),(30,72+dy),(29,80+dy),(21,80+dy)], TC, O)
    ln(21, 73+dy, 29, 73+dy, TC2)
    for i in range(3): pt(22+i*3, 76+dy, TC2)

    # Right upper arm
    p([(66,37+dy),(77,37+dy),(76,56+dy),(67,56+dy)], IV, O)
    r(75, 37+dy, 77, 56+dy, IV3)
    r(66, 37+dy, 68, 56+dy, IV2)
    el(65, 54+dy, 77, 62+dy, IV2, O)
    p([(66,60+dy),(76,60+dy),(75,73+dy),(67,73+dy)], IV3, O)
    p([(66,72+dy),(76,72+dy),(75,80+dy),(67,80+dy)], TC, O)
    ln(67, 73+dy, 75, 73+dy, TC2)
    for i in range(3): pt(68+i*3, 76+dy, TC2)


def draw_attack_arms(r, p, el, ln, pt, d, frame: int, dy=0):
    """
    Right arm (punching) + left arm (counterbalance) for each attack frame.
    Frame 0-1: anticipation  Frame 2: wind-up  Frame 3: launch
    Frame 4: SMEAR           Frame 5-6: contact  Frame 7: follow-through
    Frame 8-9: recovery
    """
    # ── LEFT ARM (counterbalance — mostly static, raises during wind-up) ──────
    if frame in (2, 3):
        # Guard position — raised forward
        p([(19,37+dy),(30,37+dy),(31,52+dy),(22,52+dy)], IV, O)
        r(19, 37+dy, 20, 52+dy, IV3)
        el(19, 50+dy, 32, 57+dy, IV2, O)
        p([(20,55+dy),(32,55+dy),(33,65+dy),(21,65+dy)], IV3, O)
        p([(21,63+dy),(33,63+dy),(33,70+dy),(21,70+dy)], TC, O)
    elif frame in (4, 5, 6, 7):
        # Pulled back hard (counter-swing to the punch)
        p([(19,38+dy),(29,35+dy),(30,52+dy),(20,55+dy)], IV, O)
        r(19, 38+dy, 20, 52+dy, IV3)
        el(18, 50+dy, 31, 58+dy, IV2, O)
        p([(19,56+dy),(30,56+dy),(30,68+dy),(19,68+dy)], IV3, O)
        p([(19,67+dy),(30,67+dy),(30,74+dy),(19,74+dy)], TC, O)
        ln(20, 68+dy, 29, 68+dy, TC2)
    elif frame in (8, 9):
        # Recovering — returning to idle
        p([(19,37+dy),(30,37+dy),(30,55+dy),(20,55+dy)], IV, O)
        r(19, 37+dy, 20, 55+dy, IV3)
        el(19, 53+dy, 31, 61+dy, IV2, O)
        p([(20,59+dy),(30,59+dy),(29,72+dy),(20,72+dy)], IV3, O)
        p([(19,71+dy),(29,71+dy),(29,79+dy),(19,79+dy)], TC, O)
        ln(20, 72+dy, 28, 72+dy, TC2)
    else:
        # Idle left arm (frames 0-1)
        p([(19,37+dy),(30,37+dy),(29,56+dy),(20,56+dy)], IV, O)
        r(19, 37+dy, 20, 56+dy, IV3)
        r(28, 37+dy, 30, 56+dy, IV2)
        el(19, 54+dy, 31, 62+dy, IV2, O)
        p([(20,60+dy),(30,60+dy),(29,73+dy),(21,73+dy)], IV3, O)
        p([(20,72+dy),(30,72+dy),(29,80+dy),(21,80+dy)], TC, O)
        ln(21, 73+dy, 29, 73+dy, TC2)
        for i in range(3): pt(22+i*3, 76+dy, TC2)

    # ── RIGHT ARM (punching toward the right) ─────────────────────────────────
    if frame == 0:
        # Combat stance — arm slightly raised and forward
        p([(66,36+dy),(77,36+dy),(77,54+dy),(67,54+dy)], IV, O)
        r(75, 36+dy, 77, 54+dy, IV3)
        r(66, 36+dy, 68, 54+dy, IV2)
        el(65, 52+dy, 78, 60+dy, IV2, O)
        p([(66,58+dy),(77,58+dy),(76,70+dy),(66,70+dy)], IV3, O)
        p([(65,69+dy),(76,69+dy),(76,77+dy),(65,77+dy)], TC, O)
        ln(66, 70+dy, 75, 70+dy, TC2)

    elif frame == 1:
        # Arm starting to coil — elbow back, fist dropping to waist
        p([(66,36+dy),(76,36+dy),(78,50+dy),(68,52+dy)], IV, O)
        r(66, 36+dy, 67, 50+dy, IV2)
        el(66, 49+dy, 80, 57+dy, IV2, O)
        p([(67,55+dy),(79,53+dy),(80,66+dy),(68,68+dy)], IV3, O)
        p([(67,65+dy),(79,64+dy),(79,72+dy),(67,73+dy)], TC, O)
        ln(68, 66+dy, 78, 65+dy, TC2)

    elif frame == 2:
        # FULL WIND-UP — fist pulled back near right hip, elbow out
        p([(64,38+dy),(72,35+dy),(76,50+dy),(66,54+dy)], IV, O)
        r(64, 38+dy, 65, 52+dy, IV2)
        el(65, 51+dy, 79, 59+dy, IV2, O)
        p([(65,57+dy),(77,55+dy),(79,68+dy),(66,70+dy)], IV3, O)
        p([(64,67+dy),(76,66+dy),(77,74+dy),(64,75+dy)], TC, O)
        ln(65, 68+dy, 76, 67+dy, TC2)

    elif frame == 3:
        # LAUNCH — arm uncoiling, moving up and forward
        p([(65,36+dy),(76,36+dy),(80,50+dy),(67,52+dy)], IV, O)
        r(65, 36+dy, 66, 50+dy, IV2)
        el(66, 48+dy, 81, 56+dy, IV2, O)
        p([(67,54+dy),(80,52+dy),(84,62+dy),(70,64+dy)], IV3, O)
        p([(70,61+dy),(83,60+dy),(84,68+dy),(70,69+dy)], TC, O)
        ln(71, 62+dy, 83, 61+dy, TC2)

    elif frame == 4:
        # ── SMEAR FRAME — the Hyourinjutsu money shot ─────────────────────────
        # Draw elongated diagonal streak: fist sweeps from (72,64) to (93,38)
        # Main smear body (wide diagonal polygon)
        p([
            (64, 62+dy), (74, 56+dy),   # back of streak (where arm was)
            (95, 35+dy), (96, 44+dy),   # front tip (where fist is going)
            (82, 50+dy), (70, 68+dy)    # lower edge of streak
        ], IV3, O)

        # Lighter leading edge of smear (motion blur effect)
        p([
            (80, 40+dy), (95, 35+dy),
            (96, 44+dy), (85, 48+dy)
        ], SMR)

        # Fist at the tip of the smear
        p([(90,33+dy),(96,33+dy),(96,44+dy),(90,44+dy)], TC, O)

        # Motion speed lines (3 thin lines extending right past fist)
        ln(94, 36+dy, 96, 36+dy, IV2)
        ln(94, 39+dy, 96, 39+dy, IV2)
        ln(94, 42+dy, 96, 42+dy, IV2)

        # Ghost of the arm at launch position (semi-transparent trail)
        p([
            (65,36+dy),(74,36+dy),(78,50+dy),(68,52+dy)
        ], IV3)

    elif frame in (5, 6):
        # CONTACT — arm fully extended horizontal, fist at right edge
        # Upper arm (horizontal)
        p([(66,35+dy),(78,35+dy),(78,45+dy),(66,45+dy)], IV, O)
        r(66, 35+dy, 68, 45+dy, IV2)
        r(76, 35+dy, 78, 45+dy, IV3)
        # Forearm (horizontal, extending right)
        p([(77,35+dy),(92,35+dy),(92,45+dy),(77,45+dy)], IV3, O)
        # Fist — nearly at right frame edge
        p([(90,33+dy),(96,33+dy),(96,47+dy),(90,47+dy)], TC, O)
        ln(91, 34+dy, 95, 34+dy, TC2)
        for i in range(3): pt(92, 37+dy+i*3, TC2)

        # Frame 6: add tiny shake (1px)
        if frame == 6:
            p([(66,36+dy),(78,36+dy),(78,46+dy),(66,46+dy)], IV, O)

    elif frame == 7:
        # FOLLOW-THROUGH — arm slightly dropping, body still forward
        p([(66,36+dy),(78,36+dy),(78,47+dy),(66,47+dy)], IV, O)
        r(66, 36+dy, 68, 47+dy, IV2)
        r(76, 36+dy, 78, 47+dy, IV3)
        p([(77,37+dy),(91,37+dy),(92,48+dy),(77,48+dy)], IV3, O)
        p([(89,35+dy),(96,35+dy),(96,49+dy),(89,49+dy)], TC, O)
        ln(90, 36+dy, 95, 36+dy, TC2)

    elif frame == 8:
        # RECOVER 1 — arm bending back inward
        p([(66,36+dy),(77,36+dy),(80,50+dy),(68,52+dy)], IV, O)
        r(66, 36+dy, 67, 50+dy, IV2)
        el(66, 49+dy, 81, 57+dy, IV2, O)
        p([(67,55+dy),(80,53+dy),(82,65+dy),(69,67+dy)], IV3, O)
        p([(69,63+dy),(81,62+dy),(82,70+dy),(69,71+dy)], TC, O)

    elif frame == 9:
        # RECOVER 2 — near idle
        p([(66,37+dy),(77,37+dy),(77,55+dy),(67,55+dy)], IV, O)
        r(75, 37+dy, 77, 55+dy, IV3)
        r(66, 37+dy, 68, 55+dy, IV2)
        el(65, 53+dy, 78, 61+dy, IV2, O)
        p([(66,59+dy),(76,59+dy),(75,71+dy),(67,71+dy)], IV3, O)
        p([(65,70+dy),(76,70+dy),(75,78+dy),(65,78+dy)], TC, O)
        ln(66, 71+dy, 74, 71+dy, TC2)


def draw_neck_collar(r, p, ln, dy=0, lean=0):
    sl = lean
    r(43, 28+dy, 53, 36+dy, SK, O)
    r(43, 28+dy, 44, 36+dy, SK2)
    r(52, 28+dy, 53, 36+dy, SKH)
    p([(30+sl,36+dy),(43,29+dy),(43,37+dy),(30+sl,40+dy)], IV2, O)
    p([(53,29+dy),(66,36+dy),(66,40+dy),(53,37+dy)], IV2, O)


def draw_head(r, p, el, ln, pt, dy=0):
    """Yaniv's head — real likeness (dark messy hair, round face, warm skin)."""
    # Hair mass
    el(35,  5+dy, 61, 26+dy, HR)
    r(35, 14+dy, 37, 30+dy, HR)
    r(59, 14+dy, 61, 30+dy, HR)
    r(36,  5+dy, 60, 14+dy, HR)

    # Hair texture — messy tufts
    r(38,  5+dy, 55,  8+dy, HR2)
    r(40,  6+dy, 53,  7+dy, HR3)
    p([(38,8+dy),(42,5+dy),(46,8+dy),(44,10+dy),(40,10+dy)], HR3)
    p([(46,8+dy),(50,5+dy),(54,8+dy),(52,10+dy),(48,10+dy)], HR2)
    p([(52,8+dy),(56,6+dy),(59,9+dy),(57,11+dy),(53,10+dy)], HR3)
    ln(38, 11+dy, 40, 14+dy, HR2)

    # Face oval — round, full cheeks
    el(36, 13+dy, 60, 38+dy, SK)
    el(53, 22+dy, 62, 38+dy, SK2)
    r(55, 22+dy, 59, 36+dy, SK2)
    el(34, 22+dy, 43, 38+dy, SK2)
    r(36, 28+dy, 40, 36+dy, SK2)
    r(41, 35+dy, 55, 38+dy, SK2)
    r(43, 14+dy, 53, 19+dy, SKH)

    # Ears
    el(33, 21+dy, 37, 28+dy, SK,  O)
    el(59, 21+dy, 63, 28+dy, SK2, O)
    pt(34, 24+dy, SK2); pt(61, 24+dy, SK2)

    # Eyebrows — natural arch
    ln(39, 18+dy, 47, 17+dy, HR, 2)
    ln(49, 17+dy, 57, 18+dy, HR, 2)

    # Left eye
    r(39, 21+dy, 48, 28+dy, SK2)
    r(40, 22+dy, 47, 28+dy, O)
    r(40, 22+dy, 47, 27+dy, (255,255,255))
    r(41, 23+dy, 46, 27+dy, EY)
    r(42, 23+dy, 45, 26+dy, EY2)
    r(41, 23+dy, 43, 25+dy, O)
    pt(44, 23+dy, (255,255,255))
    ln(40, 22+dy, 47, 22+dy, O, 2)

    # Right eye
    r(48, 21+dy, 57, 28+dy, SK2)
    r(49, 22+dy, 56, 28+dy, O)
    r(49, 22+dy, 56, 27+dy, (255,255,255))
    r(50, 23+dy, 55, 27+dy, EY)
    r(51, 23+dy, 54, 26+dy, EY2)
    r(53, 23+dy, 55, 25+dy, O)
    pt(51, 23+dy, (255,255,255))
    ln(49, 22+dy, 56, 22+dy, O, 2)

    # Nose
    pt(47, 30+dy, SK2); pt(48, 31+dy, SK2); pt(49, 30+dy, SK2)

    # Mouth — smirk
    ln(43, 33+dy, 53, 33+dy, SK2)
    pt(43, 33+dy, O); pt(53, 33+dy, O)
    pt(44, 34+dy, SK2); pt(52, 34+dy, SK2)

    # Head outlines (on top)
    el(36, 13+dy, 60, 38+dy, ol=O)
    el(35,  5+dy, 61, 26+dy, ol=O)
    ln(35, 18+dy, 35, 28+dy, O)
    ln(61, 18+dy, 61, 28+dy, O)
    ln(36,  5+dy, 42,  4+dy, O)
    ln(42,  4+dy, 48,  5+dy, O)
    ln(48,  4+dy, 54,  5+dy, O)
    ln(54,  4+dy, 60,  6+dy, O)


# ── Frame assemblers ──────────────────────────────────────────────────────────

def make_idle_frame(dy: int = 0) -> Image.Image:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, r, p, el, ln, pt = make_draw(img)
    draw_lower_body(r, p, dy)
    draw_torso(r, p, ln, pt, dy, lean=0)
    draw_idle_arms(r, p, el, ln, pt, dy)
    draw_neck_collar(r, p, ln, dy, lean=0)
    draw_head(r, p, el, ln, pt, dy)
    return img


def make_attack_frame(frame: int) -> Image.Image:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, r, p, el, ln, pt = make_draw(img)
    dy = 0

    # Torso lean: increases as punch extends, peaks at contact
    lean_map = {0:1, 1:1, 2:-1, 3:2, 4:3, 5:4, 6:4, 7:3, 8:2, 9:1}
    lean = lean_map.get(frame, 0)

    draw_lower_body(r, p, dy)
    draw_torso(r, p, ln, pt, dy, lean=lean)
    draw_attack_arms(r, p, el, ln, pt, d, frame, dy)
    draw_neck_collar(r, p, ln, dy, lean=lean)
    draw_head(r, p, el, ln, pt, dy)
    return img


# ── Sheet generation ──────────────────────────────────────────────────────────

IDLE_FRAMES   = 8
WALK_FRAMES   = 8
ATTACK_FRAMES = 10
MAX_COLS      = ATTACK_FRAMES
ROWS          = 3

BREATH = [0, -1, -1, -1, 0, 1, 1, 1]

sheet = Image.new("RGBA", (W * MAX_COLS, H * ROWS), (0, 0, 0, 0))

# Row 0 — idle
for i in range(IDLE_FRAMES):
    frame = make_idle_frame(BREATH[i])
    sheet.paste(frame, (i * W, 0))

# Row 1 — walk (placeholder: idle frames + leg oscillation)
for i in range(WALK_FRAMES):
    frame = make_idle_frame(BREATH[i])
    sheet.paste(frame, (i * W, H))

# Row 2 — attack
for i in range(ATTACK_FRAMES):
    frame = make_attack_frame(i)
    sheet.paste(frame, (i * W, H * 2))

out = Path(__file__).parent.parent / "characters" / "yaniv" / "sheets" / "sheet.png"
out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(str(out))
print(f"Saved: {out}")
print(f"Sheet: {W*MAX_COLS}x{H*ROWS}px — rows: idle / walk / attack")
