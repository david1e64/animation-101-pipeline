"""
Full animation preview — all 8 states for both characters.
Keys:
  1=idle  2=walk  3=attack  4=hit  5=special  6=victory  7=death  8=dash
  SPACE=Yaniv attack   H=impact flash   ESC=quit
"""
import sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "engine"))

try:
    import pygame
    from character import Character
    from renderer  import Renderer, SCREEN_W, SCREEN_H
    from arena     import Arena

    pygame.init()
    print("pygame OK")

    renderer = Renderer()
    arena    = Arena()

    FLOOR_Y = int(SCREEN_H * 0.58)
    CHAR_Y  = FLOOR_Y - 4
    yaniv = Character("yaniv", x=int(SCREEN_W * 0.32), y=CHAR_Y, facing=1)
    or_   = Character("or",   x=int(SCREEN_W * 0.68), y=CHAR_Y, facing=-1)
    print(f"yaniv sheet: {yaniv.sheet.get_size() if yaniv.sheet else 'MISSING'}")
    print(f"or sheet:    {or_.sheet.get_size()    if or_.sheet    else 'MISSING'}")

    font_sm = pygame.font.SysFont(None, 22)
    font_md = pygame.font.SysFont(None, 30)

    ONE_SHOT = {"attack", "hit", "special", "victory", "death", "dash"}
    KEY_ANIMS = {
        pygame.K_1: "idle",   pygame.K_2: "walk",    pygame.K_3: "attack",
        pygame.K_4: "hit",    pygame.K_5: "special",  pygame.K_6: "victory",
        pygame.K_7: "death",  pygame.K_8: "dash",
    }

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    yaniv.play("attack")
                    or_.play("hit")
                elif event.key == pygame.K_h:
                    cx, cy = yaniv.center()
                    renderer.hit(cx, cy, color=(255, 200, 60), flash_color=(255, 255, 255))
                elif event.key in KEY_ANIMS:
                    anim = KEY_ANIMS[event.key]
                    yaniv.play(anim)
                    or_.play(anim)

        dt = min(renderer.clock.tick(60) / 1000.0, 0.05)

        arena.update(dt)
        yaniv.update(dt)
        or_.update(dt)
        renderer.shake.update(dt)
        renderer.flash.update(dt)
        renderer.afterimages.update(dt)
        renderer.particles.update(dt)

        # Auto-return one-shot anims to idle
        for char in (yaniv, or_):
            if char.current_anim in ONE_SHOT and char.anim_done:
                char.play("idle")

        # Capture afterimages on fast anims
        for char in (yaniv, or_):
            if char.current_anim in {"dash", "special", "attack"}:
                frame = char.get_frame_surface()
                pos   = char.screen_pos()
                if frame and pos:
                    renderer.afterimages.capture(frame, pos[0], pos[1], tint=(80, 160, 255))

        renderer._canvas.fill((0, 0, 0))
        arena.draw(renderer._canvas)

        for char in (yaniv, or_):
            sw = char.sprite_w * char.scale
            arena.draw_shadow(renderer._canvas, char.x, sw, FLOOR_Y)

        renderer.draw_afterimages()
        yaniv.draw(renderer._canvas)
        or_.draw(renderer._canvas)
        renderer.draw_particles()
        renderer.draw_flash()

        # HUD
        margin, bar_w, bar_h = 30, 300, 16
        for char, x, flip in [(yaniv, margin, False), (or_, SCREEN_W - margin - bar_w, True)]:
            bg = pygame.Surface((bar_w, bar_h), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 140))
            renderer._canvas.blit(bg, (x, margin))
            fill = int(bar_w * char.hp / 100)
            for i in range(fill):
                t = i / bar_w
                r = int(50 + t * 180); g = int(200 - t * 60)
                bx = (x + bar_w - 1 - i) if flip else (x + i)
                pygame.draw.line(renderer._canvas, (r, g, 60), (bx, margin), (bx, margin + bar_h))
            pygame.draw.rect(renderer._canvas, (200, 200, 200), (x, margin, bar_w, bar_h), 1)
            name_s = font_md.render(char.config["name"], True, (255, 255, 255))
            nx = (x + bar_w - name_s.get_width()) if flip else x
            renderer._canvas.blit(name_s, (nx, margin - 22))

        # Debug label
        lbl = font_sm.render(
            f"Yaniv:{yaniv.current_anim}[{yaniv.frame_index}]  Or:{or_.current_anim}[{or_.frame_index}]  "
            f"1-8=anims  SPACE=fight  H=impact  ESC=quit",
            True, (120, 120, 140))
        renderer._canvas.blit(lbl, (SCREEN_W // 2 - lbl.get_width() // 2, SCREEN_H - 22))

        ox, oy = renderer.shake.offset
        renderer.screen.fill((0, 0, 0))
        renderer.screen.blit(renderer._canvas, (ox, oy))
        pygame.display.flip()

    renderer.quit()
    print("Exited cleanly.")

except Exception:
    traceback.print_exc()
    input("Press Enter to close...")
