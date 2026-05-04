"""
Yaniv preview — cinematic arena presentation.
SPACE = attack   H = impact   1-7 = anims   ESC = quit
"""
import sys
import pygame
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from character import Character
from renderer  import Renderer, SCREEN_W, SCREEN_H, FPS
from arena     import Arena

ONE_SHOT = {"attack", "hit", "special", "victory", "death", "dash"}
FLOOR_Y  = int(SCREEN_H * 0.58)
CHAR_Y   = FLOOR_Y - 4


def draw_speed_lines(surface: pygame.Surface, cx: int, cy: int,
                     count: int = 14, length: int = 90):
    import math, random
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        x1 = cx + int(math.cos(angle) * 20)
        y1 = cy + int(math.sin(angle) * 20)
        x2 = cx + int(math.cos(angle) * (20 + length))
        y2 = cy + int(math.sin(angle) * (20 + length))
        pygame.draw.line(surface, (255, 255, 180), (x1, y1), (x2, y2), 1)


def run_preview():
    renderer = Renderer()
    arena    = Arena()

    yaniv = Character("yaniv", x=int(SCREEN_W * 0.32), y=CHAR_Y, facing=1)
    or_   = Character("or",   x=int(SCREEN_W * 0.68), y=CHAR_Y, facing=-1)

    font_sm = pygame.font.SysFont(None, 22)
    font_md = pygame.font.SysFont(None, 30)

    speed_lines_timer = 0.0
    show_speed_lines  = False

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_SPACE, pygame.K_3):
                    yaniv.play("attack")
                    show_speed_lines = False
                elif event.key == pygame.K_1: yaniv.play("idle")
                elif event.key == pygame.K_2: yaniv.play("walk")
                elif event.key == pygame.K_4: yaniv.play("hit")
                elif event.key == pygame.K_5: yaniv.play("special")
                elif event.key == pygame.K_6: yaniv.play("victory")
                elif event.key == pygame.K_7: yaniv.play("death")
                elif event.key == pygame.K_h:
                    cx, cy = yaniv.center()
                    renderer.hit(cx, cy, color=(255,200,60),
                                 flash_color=(255,255,255))
                    show_speed_lines  = True
                    speed_lines_timer = 0.18

        dt = min(renderer.clock.tick(FPS) / 1000.0, 0.05)

        # ── logic ──────────────────────────────────────────────────────────────
        arena.update(dt)
        yaniv.update(dt)
        or_.update(dt)
        renderer.shake.update(dt)
        renderer.flash.update(dt)
        renderer.afterimages.update(dt)
        renderer.particles.update(dt)

        if yaniv.current_anim in ONE_SHOT and yaniv.anim_done:
            yaniv.play("idle")
        if or_.current_anim in ONE_SHOT and or_.anim_done:
            or_.play("idle")

        # trigger impact effects at attack contact frame (frame 5)
        if yaniv.current_anim == "attack" and yaniv.frame_index == 5:
            if not getattr(yaniv, "_hit_triggered", False):
                cx, cy = yaniv.center()
                renderer.hit(cx, cy, color=(120,200,255),
                             flash_color=(180,220,255), shake=14)
                show_speed_lines  = True
                speed_lines_timer = 0.14
                yaniv._hit_triggered = True
        if yaniv.current_anim != "attack":
            yaniv._hit_triggered = False

        if speed_lines_timer > 0:
            speed_lines_timer -= dt
        else:
            show_speed_lines = False

        # ── draw ───────────────────────────────────────────────────────────────
        renderer._canvas.fill((0, 0, 0))
        arena.draw(renderer._canvas)

        # ground shadows
        for char in (yaniv, or_):
            sw = char.sprite_w * char.scale
            arena.draw_shadow(renderer._canvas, char.x, sw, FLOOR_Y)

        # afterimages behind characters
        renderer.draw_afterimages()

        # capture afterimages on fast anims
        for char in (yaniv, or_):
            if char.current_anim in {"dash", "special", "attack"}:
                frame = char.get_frame_surface()
                pos   = char.screen_pos()
                if frame and pos:
                    renderer.afterimages.capture(frame, pos[0], pos[1],
                                                 tint=(80, 160, 255))

        yaniv.draw(renderer._canvas)
        or_.draw(renderer._canvas)

        # speed lines on impact
        if show_speed_lines:
            cx, cy = yaniv.center()
            draw_speed_lines(renderer._canvas, cx, cy)

        renderer.draw_particles()
        renderer.draw_flash()

        # HUD — styled
        _draw_hud(renderer._canvas, yaniv, or_, font_md)

        # debug label
        lbl = font_sm.render(
            f"{yaniv.current_anim}  f{yaniv.frame_index}  "
            f"SPACE=attack  H=impact  1-7=anims  ESC=quit",
            True, (120, 120, 140))
        renderer._canvas.blit(lbl, (SCREEN_W//2 - lbl.get_width()//2, SCREEN_H - 22))

        # apply shake and flip
        ox, oy = renderer.shake.offset
        renderer.screen.fill((0, 0, 0))
        renderer.screen.blit(renderer._canvas, (ox, oy))
        pygame.display.flip()
        renderer.frame_count += 1

    renderer.quit()


def _draw_hud(surface: pygame.Surface, p1, p2, font):
    margin, bar_w, bar_h = 30, 300, 16
    font_sm = pygame.font.SysFont(None, 19)

    def hp_bar(char, x, flip=False):
        bg = pygame.Surface((bar_w, bar_h), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 140))
        surface.blit(bg, (x, margin))
        fill = int(bar_w * char.hp / 100)
        for i in range(fill):
            t = i / bar_w
            r = int(50 + t * 180)
            g = int(200 - t * 60)
            bv = 60
            bx = (x + bar_w - 1 - i) if flip else (x + i)
            pygame.draw.line(surface, (r, g, bv),
                             (bx, margin), (bx, margin + bar_h))
        pygame.draw.rect(surface, (200, 200, 200), (x, margin, bar_w, bar_h), 1)
        name = font.render(char.config["name"], True, (255, 255, 255))
        nx = (x + bar_w - name.get_width()) if flip else x
        surface.blit(name, (nx, margin - 22))
        title = font_sm.render(char.config["title"], True, (160, 200, 255))
        tx = (x + bar_w - title.get_width()) if flip else x
        surface.blit(title, (tx, margin + bar_h + 4))

    hp_bar(p1, margin, flip=False)
    hp_bar(p2, SCREEN_W - margin - bar_w, flip=True)


if __name__ == "__main__":
    run_preview()
