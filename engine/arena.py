"""
Animated battle arena background.
Hyourinjutsu-style: dramatic sky, glowing ground, layered parallax, energy atmosphere.
"""
import pygame
import math
import random
from pathlib import Path

SCREEN_W = 960
SCREEN_H = 540


class Arena:
    def __init__(self):
        self.t = 0.0
        self._bg    = self._build_bg()
        self._floor = self._build_floor()
        self._stars = [(random.randint(0, SCREEN_W), random.randint(0, int(SCREEN_H*0.55)),
                        random.uniform(0.3, 1.0)) for _ in range(120)]
        self._energy_particles = [self._new_energy() for _ in range(40)]

    # ── static layer builders ─────────────────────────────────────────────────

    def _build_bg(self) -> pygame.Surface:
        surf = pygame.Surface((SCREEN_W, SCREEN_H))
        horizon = int(SCREEN_H * 0.58)
        # Sky gradient — deep midnight purple → dark indigo at horizon
        for y in range(horizon):
            t = y / horizon
            r = int(8  + t * 18)
            g = int(4  + t * 8)
            b = int(28 + t * 48)
            pygame.draw.line(surf, (r, g, b), (0, y), (SCREEN_W, y))
        # Ground gradient — dark teal/stone
        for y in range(horizon, SCREEN_H):
            t = (y - horizon) / (SCREEN_H - horizon)
            r = int(12 + t * 8)
            g = int(14 + t * 10)
            b = int(18 + t * 12)
            pygame.draw.line(surf, (r, g, b), (0, y), (SCREEN_W, y))
        return surf

    def _build_floor(self) -> pygame.Surface:
        surf = pygame.Surface((SCREEN_W, 140), pygame.SRCALPHA)
        horizon_y = 0
        # Perspective grid lines (receding to centre vanishing point)
        vp_x = SCREEN_W // 2
        for i in range(18):
            x_bottom = int(i * SCREEN_W / 17)
            t = i / 17
            alpha = int(60 - abs(t - 0.5) * 80)
            alpha = max(10, alpha)
            col = (40, 180, 200, alpha)
            line_surf = pygame.Surface((SCREEN_W, 140), pygame.SRCALPHA)
            pygame.draw.line(line_surf, col, (vp_x, horizon_y), (x_bottom, 139), 1)
            surf.blit(line_surf, (0, 0))
        # Horizontal depth lines
        for i in range(6):
            t = (i+1) / 7
            y = int(t * 139)
            alpha = int(20 + t * 50)
            col = (40, 180, 200, alpha)
            pygame.draw.line(surf, col, (0, y), (SCREEN_W, y), 1)
        return surf

    def _new_energy(self) -> dict:
        return {
            "x":    random.uniform(0, SCREEN_W),
            "y":    random.uniform(SCREEN_H * 0.3, SCREEN_H * 0.62),
            "vy":   random.uniform(-25, -80),
            "vx":   random.uniform(-15, 15),
            "life": random.uniform(0, 1.5),
            "max":  random.uniform(1.0, 2.5),
            "r":    random.randint(2, 5),
            "hue":  random.choice(["blue", "purple", "cyan"]),
        }

    def _energy_color(self, hue: str, alpha: int) -> tuple:
        if hue == "blue":   return (60,  140, 255, alpha)
        if hue == "purple": return (160,  60, 255, alpha)
        return                     (40,  220, 240, alpha)

    # ── update + draw ─────────────────────────────────────────────────────────

    def update(self, dt: float):
        self.t += dt
        for p in self._energy_particles:
            p["x"]    += p["vx"] * dt
            p["y"]    += p["vy"] * dt
            p["life"] += dt
            if p["life"] >= p["max"] or p["y"] < SCREEN_H * 0.1:
                p.update(self._new_energy())

    def draw(self, surface: pygame.Surface):
        # Static background
        surface.blit(self._bg, (0, 0))

        horizon_y = int(SCREEN_H * 0.58)

        # Animated moon / energy orb in sky
        mx = SCREEN_W // 2 + int(math.sin(self.t * 0.08) * 30)
        my = int(SCREEN_H * 0.14)
        self._draw_glow(surface, mx, my, 80, (120, 80, 255), 18)
        pygame.draw.circle(surface, (200, 180, 255), (mx, my), 18)
        pygame.draw.circle(surface, (240, 230, 255), (mx, my), 12)

        # Stars — twinkle
        for sx, sy, brightness in self._stars:
            twinkle = 0.5 + 0.5 * math.sin(self.t * 2.5 + sx * 0.3)
            alpha = int(brightness * twinkle * 200)
            s = pygame.Surface((3, 3), pygame.SRCALPHA)
            s.fill((220, 220, 255, alpha))
            surface.blit(s, (sx-1, sy-1))

        # Distant mountain silhouettes
        self._draw_mountains(surface, horizon_y)

        # Horizon glow
        self._draw_glow(surface, SCREEN_W//2, horizon_y, 500, (60, 40, 180), 60)

        # Perspective floor grid
        surface.blit(self._floor, (0, horizon_y - 2))

        # Floor glow line at horizon
        glow_alpha = int(140 + 60 * math.sin(self.t * 1.2))
        pygame.draw.line(surface, (60, 200, 220), (0, horizon_y), (SCREEN_W, horizon_y), 2)
        g_surf = pygame.Surface((SCREEN_W, 8), pygame.SRCALPHA)
        g_surf.fill((60, 200, 220, 40))
        surface.blit(g_surf, (0, horizon_y - 3))

        # Floating energy particles
        for p in self._energy_particles:
            alpha = max(0, min(255, int(200 * (1.0 - p["life"] / p["max"]))))
            col = self._energy_color(p["hue"], alpha)
            s = pygame.Surface((p["r"]*2, p["r"]*2), pygame.SRCALPHA)
            pygame.draw.circle(s, col, (p["r"], p["r"]), p["r"])
            surface.blit(s, (int(p["x"]) - p["r"], int(p["y"]) - p["r"]))

        # Atmospheric side pillars of light
        for side_x in (int(SCREEN_W*0.12), int(SCREEN_W*0.88)):
            pillar = pygame.Surface((40, horizon_y), pygame.SRCALPHA)
            for py in range(horizon_y):
                a = int(15 * (1 - py/horizon_y) * (0.6 + 0.4*math.sin(self.t+side_x)))
                pillar.fill((100, 80, 255, a), (0, py, 40, 1))
            surface.blit(pillar, (side_x - 20, 0))

    def _draw_mountains(self, surface: pygame.Surface, horizon_y: int):
        pts_far = [
            (0, horizon_y),
            (60, horizon_y-55), (140, horizon_y-40),
            (210, horizon_y-90), (300, horizon_y-55),
            (380, horizon_y-105),(460, horizon_y-70),
            (540, horizon_y-85), (620, horizon_y-60),
            (700, horizon_y-110),(780, horizon_y-65),
            (860, horizon_y-80), (SCREEN_W, horizon_y-45),
            (SCREEN_W, horizon_y),
        ]
        pygame.draw.polygon(surface, (22, 18, 42), pts_far)

        pts_near = [
            (0, horizon_y),
            (80, horizon_y-35), (160, horizon_y-20),
            (260, horizon_y-60),(360, horizon_y-30),
            (460, horizon_y-50),(560, horizon_y-25),
            (660, horizon_y-55),(760, horizon_y-28),
            (860, horizon_y-45),(SCREEN_W, horizon_y-20),
            (SCREEN_W, horizon_y),
        ]
        pygame.draw.polygon(surface, (16, 13, 32), pts_near)

    def _draw_glow(self, surface, cx, cy, radius, color, steps):
        for i in range(steps, 0, -1):
            alpha = int(80 * (i / steps) ** 2)
            r = int(radius * i / steps)
            s = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*color, alpha), (r, r), r)
            surface.blit(s, (cx - r, cy - r))

    def draw_shadow(self, surface: pygame.Surface, char_x: int,
                    char_w: int, floor_y: int):
        """Ellipse shadow under character feet."""
        sw = int(char_w * 0.7)
        sh = 10
        s = pygame.Surface((sw, sh), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (0, 0, 0, 90), (0, 0, sw, sh))
        surface.blit(s, (char_x - sw//2, floor_y - sh//2))
