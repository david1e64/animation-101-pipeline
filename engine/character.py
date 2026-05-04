import pygame
import json
from pathlib import Path

CHARACTERS_DIR = Path(__file__).parent.parent / "characters"


class Character:
    def __init__(self, name: str, x: int, y: int, facing: int = 1):
        self.name = name.lower()
        self.x = x
        self.y = y
        self.facing = facing  # 1 = right, -1 = left
        self.current_anim = "idle"
        self.frame_index = 0
        self.frame_timer = 0
        self.hp = 100
        self._anim_done = False

        config_path = CHARACTERS_DIR / self.name / "config.json"
        with open(config_path) as f:
            self.config = json.load(f)

        self.sprite_w, self.sprite_h = self.config["sprite_size"]
        self.scale = self.config["scale"]
        self.animations = self.config["animations"]

        sheet_path = CHARACTERS_DIR / self.name / "sheets" / "sheet.png"
        if sheet_path.exists():
            raw = pygame.image.load(str(sheet_path)).convert_alpha()
            self.sheet = pygame.transform.scale(
                raw,
                (raw.get_width() * self.scale, raw.get_height() * self.scale)
            )
        else:
            self.sheet = None

    @property
    def anim_done(self) -> bool:
        return self._anim_done

    def play(self, anim: str):
        if anim != self.current_anim:
            self.current_anim = anim
            self.frame_index = 0
            self.frame_timer = 0
            self._anim_done = False

    def update(self, dt: float):
        self._anim_done = False
        anim = self.animations[self.current_anim]
        fps = anim["fps"]
        self.frame_timer += dt
        if self.frame_timer >= 1.0 / fps:
            self.frame_timer = 0
            next_frame = self.frame_index + 1
            if next_frame >= anim["frames"]:
                self._anim_done = True
                self.frame_index = 0   # loop
            else:
                self.frame_index = next_frame

    def get_frame_surface(self) -> pygame.Surface | None:
        if self.sheet is None:
            return None
        anim = self.animations[self.current_anim]
        sw = self.sprite_w * self.scale
        sh = self.sprite_h * self.scale
        # fall back to idle (row 0) if this animation row isn't in the sheet yet
        row = anim["row"]
        if (row + 1) * sh > self.sheet.get_height():
            row = 0
            frame_index = self.frame_index % self.animations["idle"]["frames"]
        else:
            frame_index = self.frame_index
        src_rect = pygame.Rect(frame_index * sw, row * sh, sw, sh)
        frame = self.sheet.subsurface(src_rect).copy()
        if self.facing == -1:
            frame = pygame.transform.flip(frame, True, False)
        return frame

    def draw(self, surface: pygame.Surface) -> tuple[int, int] | None:
        """Draw character and return (draw_x, draw_y) top-left for afterimage capture."""
        sw = self.sprite_w * self.scale
        sh = self.sprite_h * self.scale
        dx = self.x - sw // 2
        dy = self.y - sh

        frame = self.get_frame_surface()
        if frame is None:
            self._draw_placeholder(surface, dx, dy, sw, sh)
            return None

        surface.blit(frame, (dx, dy))
        return (dx, dy)

    def _draw_placeholder(self, surface, dx, dy, sw, sh):
        rect = pygame.Rect(dx, dy, sw, sh)
        pygame.draw.rect(surface, (80, 80, 200), rect, 2)
        font = pygame.font.SysFont(None, 24)
        label = font.render(self.config["name"], True, (255, 255, 255))
        surface.blit(label, (rect.x + 4, rect.y + 4))
        anim_label = font.render(self.current_anim, True, (200, 200, 100))
        surface.blit(anim_label, (rect.x + 4, rect.y + 24))

    def screen_pos(self) -> tuple[int, int]:
        sw = self.sprite_w * self.scale
        sh = self.sprite_h * self.scale
        return (self.x - sw // 2, self.y - sh)

    def center(self) -> tuple[int, int]:
        return (self.x, self.y - (self.sprite_h * self.scale) // 2)
