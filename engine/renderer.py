import pygame
from pathlib import Path
from effects import ScreenShake, ImpactFlash, ParticleSystem, AfterimageTrail

SCREEN_W = 960
SCREEN_H = 540
FPS = 60
ASSETS_DIR = Path(__file__).parent.parent / "assets"


class Renderer:
    def __init__(self, output_dir: Path | None = None):
        pygame.init()
        self.output_dir = output_dir
        self.recording = output_dir is not None

        self._canvas = pygame.Surface((SCREEN_W, SCREEN_H))

        if self.recording:
            self.screen = None
        else:
            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
            pygame.display.set_caption("Animation 101")

        # expose surface for character drawing — shake is applied at end_frame
        self.surface = self._canvas

        self.clock = pygame.time.Clock()
        self.frame_count = 0
        self.background = self._load_background()

        self.shake = ScreenShake()
        self.flash = ImpactFlash()
        self.particles = ParticleSystem()
        self.afterimages = AfterimageTrail()

    def _load_background(self) -> pygame.Surface:
        bg_dir = ASSETS_DIR / "backgrounds"
        for ext in ("*.png", "*.jpg"):
            files = list(bg_dir.glob(ext))
            if files:
                img = pygame.image.load(str(files[0])).convert()
                return pygame.transform.scale(img, (SCREEN_W, SCREEN_H))
        bg = pygame.Surface((SCREEN_W, SCREEN_H))
        bg.fill((20, 20, 30))
        # subtle ground line
        pygame.draw.line(bg, (40, 40, 55), (0, SCREEN_H - 80), (SCREEN_W, SCREEN_H - 80), 2)
        return bg

    def begin_frame(self) -> float:
        dt = self.clock.tick(FPS) / 1000.0
        self.surface.blit(self.background, (0, 0))
        self.shake.update(dt)
        self.flash.update(dt)
        self.afterimages.update(dt)
        self.particles.update(dt)
        return dt

    def draw_afterimages(self):
        self.afterimages.draw(self.surface)

    def draw_particles(self):
        self.particles.draw(self.surface)

    def draw_flash(self):
        self.flash.draw(self.surface)

    def end_frame(self):
        # apply shake by blitting canvas onto screen with offset
        ox, oy = self.shake.offset
        if self.recording:
            out = pygame.Surface((SCREEN_W, SCREEN_H))
            out.blit(self._canvas, (ox, oy))
            path = self.output_dir / f"frame_{self.frame_count:05d}.png"
            pygame.image.save(out, str(path))
        else:
            self.screen.fill((0, 0, 0))
            self.screen.blit(self._canvas, (ox, oy))
            pygame.display.flip()
        self.frame_count += 1

    # ------------------------------------------------------------------
    # Convenience triggers (called from fight choreography)
    # ------------------------------------------------------------------

    def hit(self, x: int, y: int, color: tuple = (255, 220, 80),
            shake: int = 10, flash_color: tuple = (255, 255, 255)):
        self.shake.trigger(shake, duration=0.2)
        self.flash.trigger(flash_color, duration=0.07)
        self.particles.emit_impact(x, y, color)

    def special_hit(self, x: int, y: int, color: tuple):
        self.shake.trigger(18, duration=0.35)
        self.flash.trigger(color, duration=0.12)
        self.particles.emit_energy(x, y, color, count=32)

    def land(self, x: int, y: int):
        self.shake.trigger(5, duration=0.12)
        self.particles.emit_dust(x, y)

    def draw_hud(self, p1_hp: int, p2_hp: int, p1_name: str, p2_name: str):
        bar_w, bar_h = 300, 18
        margin = 28
        font = pygame.font.SysFont(None, 22)

        def hp_color(hp: int) -> tuple:
            if hp > 50:
                return (60, 200, 60)
            if hp > 25:
                return (220, 180, 0)
            return (220, 40, 40)

        # P1 bar
        pygame.draw.rect(self.surface, (40, 10, 10), (margin, margin, bar_w, bar_h))
        pygame.draw.rect(self.surface, hp_color(p1_hp),
                         (margin, margin, int(bar_w * p1_hp / 100), bar_h))
        pygame.draw.rect(self.surface, (180, 180, 180), (margin, margin, bar_w, bar_h), 1)
        self.surface.blit(font.render(p1_name, True, (255, 255, 255)), (margin, margin - 18))

        # P2 bar (fills right-to-left)
        p2_x = SCREEN_W - margin - bar_w
        pygame.draw.rect(self.surface, (40, 10, 10), (p2_x, margin, bar_w, bar_h))
        fill_w = int(bar_w * p2_hp / 100)
        pygame.draw.rect(self.surface, hp_color(p2_hp),
                         (p2_x + bar_w - fill_w, margin, fill_w, bar_h))
        pygame.draw.rect(self.surface, (180, 180, 180), (p2_x, margin, bar_w, bar_h), 1)
        label = font.render(p2_name, True, (255, 255, 255))
        self.surface.blit(label, (SCREEN_W - margin - label.get_width(), margin - 18))

    def quit(self):
        pygame.quit()
