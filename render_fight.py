"""
Render the Yaniv vs Or fight to MP4.
Runs headlessly in WSL (SDL_VIDEODRIVER=dummy), saves frames, encodes with FFmpeg.

Usage:
  python render_fight.py              # renders at 60fps, outputs output/yaniv_vs_or.mp4
  python render_fight.py --preview    # opens a live window instead
"""
import sys, os, subprocess, shutil, argparse
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "engine"))

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
from character import Character
from renderer  import Renderer, SCREEN_W, SCREEN_H, FPS
from arena     import Arena
from fight     import Beat, FightScript, yaniv_vs_or

FLOOR_Y  = int(SCREEN_H * 0.58)
CHAR_Y   = FLOOR_Y - 4
ONE_SHOT = {"attack", "hit", "special", "victory", "death", "dash"}

# ── Helpers ───────────────────────────────────────────────────────────────────

def draw_hud(surface, yaniv, or_, font_md, font_sm):
    margin, bar_w, bar_h = 30, 300, 16
    for char, x, flip in [(yaniv, margin, False), (or_, SCREEN_W - margin - bar_w, True)]:
        bg = pygame.Surface((bar_w, bar_h), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 140))
        surface.blit(bg, (x, margin))
        fill = int(bar_w * max(0, char.hp) / 100)
        for i in range(fill):
            t = i / bar_w
            r = int(50 + t * 180); g = int(200 - t * 60)
            bx = (x + bar_w - 1 - i) if flip else (x + i)
            pygame.draw.line(surface, (r, g, 60), (bx, margin), (bx, margin + bar_h))
        pygame.draw.rect(surface, (200, 200, 200), (x, margin, bar_w, bar_h), 1)
        name_s = font_md.render(char.config["name"], True, (255, 255, 255))
        title_s = font_sm.render(char.config["title"], True, (160, 200, 255))
        nx = (x + bar_w - name_s.get_width()) if flip else x
        tx = (x + bar_w - title_s.get_width()) if flip else x
        surface.blit(name_s,  (nx, margin - 22))
        surface.blit(title_s, (tx, margin + bar_h + 3))


def draw_speed_lines(surface, cx, cy, count=14, length=90):
    import math, random
    random.seed(int(pygame.time.get_ticks() / 50))
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        x1 = cx + int(math.cos(angle) * 20)
        y1 = cy + int(math.sin(angle) * 20)
        x2 = cx + int(math.cos(angle) * (20 + length))
        y2 = cy + int(math.sin(angle) * (20 + length))
        pygame.draw.line(surface, (255, 255, 180), (x1, y1), (x2, y2), 1)


# ── Main render loop ──────────────────────────────────────────────────────────

def run(preview=False):
    pygame.init()
    # Must set a display mode before convert_alpha() works — even in headless mode
    pygame.display.set_mode((SCREEN_W, SCREEN_H))
    if not preview:
        pygame.display.set_caption("Rendering...")

    beats, fight_duration = yaniv_vs_or()
    script = FightScript(beats)

    if preview:
        screen = pygame.display.get_surface()
        pygame.display.set_caption("Yaniv vs Or — Fight Preview")
        frames_dir = None
    else:
        screen = None
        frames_dir = ROOT / "output" / "frames"
        if frames_dir.exists():
            shutil.rmtree(frames_dir)
        frames_dir.mkdir(parents=True)
        print(f"Rendering {fight_duration}s at {FPS}fps = {int(fight_duration*FPS)} frames...")

    canvas = pygame.Surface((SCREEN_W, SCREEN_H))
    clock  = pygame.time.Clock()
    arena  = Arena()
    yaniv  = Character("yaniv", x=int(SCREEN_W * 0.32), y=CHAR_Y, facing=1)
    or_    = Character("or",    x=int(SCREEN_W * 0.68), y=CHAR_Y, facing=-1)
    font_md = pygame.font.SysFont(None, 30)
    font_sm = pygame.font.SysFont(None, 19)

    from effects import ScreenShake, ImpactFlash, ParticleSystem, AfterimageTrail
    shake       = ScreenShake()
    flash       = ImpactFlash()
    particles   = ParticleSystem()
    afterimages = AfterimageTrail()

    elapsed    = 0.0
    frame_num  = 0
    total_frames = int(fight_duration * FPS)
    speed_lines_timer = 0.0
    speed_lines_origin = (SCREEN_W // 2, SCREEN_H // 2)
    running    = True

    while running and elapsed <= fight_duration:
        # Event handling (preview mode)
        if preview:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False

        dt = 1.0 / FPS  # fixed timestep for deterministic render

        # ── Process fight beats ───────────────────────────────────────────────
        fired = script.poll(elapsed)
        for beat in fired:
            char   = yaniv if beat.actor == "yaniv" else or_
            target = or_   if beat.actor == "yaniv" else yaniv
            char.play(beat.action)

            if beat.target_hp >= 0:
                target.hp = beat.target_hp

            if beat.action in ("attack", "special"):
                cx, cy = char.center()
                renderer_hit_color = (120, 200, 255) if beat.actor == "yaniv" else (255, 160, 60)
                flash.trigger((220, 240, 255) if beat.actor == "yaniv" else (255, 220, 180),
                              duration=0.07)
                shake.trigger(12 if beat.action == "special" else 8, duration=0.18)
                particles.emit_impact(cx, cy, renderer_hit_color)
                speed_lines_timer  = 0.18
                speed_lines_origin = (cx, cy)

            elif beat.action == "death":
                shake.trigger(20, duration=0.4)
                flash.trigger((255, 80, 80), duration=0.15)
                cx, cy = char.center()
                particles.emit_energy(cx, cy, (255, 100, 50), count=28)

        # ── Update ────────────────────────────────────────────────────────────
        arena.update(dt)
        yaniv.update(dt)
        or_.update(dt)
        shake.update(dt)
        flash.update(dt)
        afterimages.update(dt)
        particles.update(dt)

        for char in (yaniv, or_):
            if char.current_anim in ONE_SHOT and char.anim_done:
                if char.current_anim != "death":
                    char.play("idle")

        if speed_lines_timer > 0:
            speed_lines_timer -= dt

        # ── Capture afterimages ───────────────────────────────────────────────
        for char in (yaniv, or_):
            if char.current_anim in {"dash", "special", "attack"}:
                f = char.get_frame_surface()
                p = char.screen_pos()
                if f and p:
                    afterimages.capture(f, p[0], p[1], tint=(80, 160, 255))

        # ── Draw ──────────────────────────────────────────────────────────────
        canvas.fill((0, 0, 0))
        arena.draw(canvas)

        for char in (yaniv, or_):
            sw = char.sprite_w * char.scale
            arena.draw_shadow(canvas, char.x, sw, FLOOR_Y)

        afterimages.draw(canvas)
        yaniv.draw(canvas)
        or_.draw(canvas)

        if speed_lines_timer > 0:
            draw_speed_lines(canvas, *speed_lines_origin)

        particles.draw(canvas)
        flash.draw(canvas)
        draw_hud(canvas, yaniv, or_, font_md, font_sm)

        # Progress bar at bottom
        prog = elapsed / fight_duration
        pygame.draw.rect(canvas, (40, 40, 40), (0, SCREEN_H - 4, SCREEN_W, 4))
        pygame.draw.rect(canvas, (80, 200, 120), (0, SCREEN_H - 4, int(SCREEN_W * prog), 4))

        # ── Output frame ──────────────────────────────────────────────────────
        ox, oy = shake.offset
        if preview:
            screen.fill((0, 0, 0))
            screen.blit(canvas, (ox, oy))
            pygame.display.flip()
            clock.tick(FPS)
        else:
            out_surf = pygame.Surface((SCREEN_W, SCREEN_H))
            out_surf.blit(canvas, (ox, oy))
            path = frames_dir / f"frame_{frame_num:05d}.png"
            pygame.image.save(out_surf, str(path))
            if frame_num % 60 == 0:
                pct = int(elapsed / fight_duration * 100)
                print(f"  {pct:3d}%  frame {frame_num}/{total_frames}  t={elapsed:.1f}s")

        elapsed   += dt
        frame_num += 1

    pygame.quit()

    if not preview:
        print(f"\nRendered {frame_num} frames. Encoding MP4...")
        encode_mp4(frames_dir)


def encode_mp4(frames_dir: Path):
    out_path = ROOT / "output" / "yaniv_vs_or.mp4"
    out_path.parent.mkdir(exist_ok=True)

    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i",  str(frames_dir / "frame_%05d.png"),
        "-c:v", "libx264",
        "-preset", "slow",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-vf", "scale=960:540",
        str(out_path),
    ]
    print("FFmpeg:", " ".join(cmd))
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        size_mb = out_path.stat().st_size / (1024 * 1024)
        print(f"\nSaved: {out_path}  ({size_mb:.1f} MB)")
        print("Cleaning up frames...")
        shutil.rmtree(frames_dir)
    else:
        print("FFmpeg error:", result.stderr[-2000:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true",
                        help="Show live window instead of rendering to MP4")
    args = parser.parse_args()
    run(preview=args.preview)
