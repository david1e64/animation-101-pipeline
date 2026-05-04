import pygame
import random
import math
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Particles
# ---------------------------------------------------------------------------

@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float        # seconds remaining
    max_life: float
    radius: float
    color: tuple
    gravity: float = 400.0

    def update(self, dt: float) -> bool:
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        return self.life > 0

    def draw(self, surface: pygame.Surface):
        alpha = int(255 * (self.life / self.max_life))
        r = max(1, int(self.radius * (self.life / self.max_life)))
        color = (*self.color[:3], alpha)
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, color, (r, r), r)
        surface.blit(s, (int(self.x) - r, int(self.y) - r))


class ParticleSystem:
    def __init__(self):
        self.particles: list[Particle] = []

    def emit_impact(self, x: int, y: int, color: tuple = (255, 220, 80), count: int = 18):
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(80, 320)
            life = random.uniform(0.25, 0.55)
            self.particles.append(Particle(
                x=x, y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed - random.uniform(50, 150),
                life=life, max_life=life,
                radius=random.uniform(2, 5),
                color=color,
                gravity=500,
            ))

    def emit_dust(self, x: int, y: int, count: int = 8):
        for _ in range(count):
            angle = random.uniform(math.pi, math.tau)
            speed = random.uniform(30, 100)
            life = random.uniform(0.3, 0.6)
            self.particles.append(Particle(
                x=x, y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                life=life, max_life=life,
                radius=random.uniform(3, 7),
                color=(180, 160, 120),
                gravity=0,
            ))

    def emit_energy(self, x: int, y: int, color: tuple, count: int = 24):
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(40, 200)
            life = random.uniform(0.4, 0.8)
            self.particles.append(Particle(
                x=x, y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                life=life, max_life=life,
                radius=random.uniform(3, 8),
                color=color,
                gravity=0,
            ))

    def update(self, dt: float):
        self.particles = [p for p in self.particles if p.update(dt)]

    def draw(self, surface: pygame.Surface):
        for p in self.particles:
            p.draw(surface)


# ---------------------------------------------------------------------------
# Afterimage trail
# ---------------------------------------------------------------------------

@dataclass
class Afterimage:
    surface: pygame.Surface
    x: int
    y: int
    life: float
    max_life: float = 0.25


class AfterimageTrail:
    def __init__(self):
        self.images: list[Afterimage] = []
        self._timer = 0.0
        self._interval = 0.04   # seconds between captures

    def capture(self, char_surface: pygame.Surface, x: int, y: int, tint: tuple = (100, 140, 255)):
        tinted = char_surface.copy()
        overlay = pygame.Surface(tinted.get_size(), pygame.SRCALPHA)
        overlay.fill((*tint, 120))
        tinted.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        life = 0.25
        self.images.append(Afterimage(surface=tinted, x=x, y=y, life=life, max_life=life))

    def update(self, dt: float):
        for img in self.images:
            img.life -= dt
        self.images = [i for i in self.images if i.life > 0]

    def draw(self, surface: pygame.Surface):
        for img in self.images:
            alpha = int(180 * (img.life / img.max_life))
            img.surface.set_alpha(alpha)
            surface.blit(img.surface, (img.x, img.y))


# ---------------------------------------------------------------------------
# Screen shake
# ---------------------------------------------------------------------------

class ScreenShake:
    def __init__(self):
        self._duration = 0.0
        self._intensity = 0
        self.offset = (0, 0)

    def trigger(self, intensity: int = 10, duration: float = 0.25):
        if intensity > self._intensity:
            self._intensity = intensity
            self._duration = duration

    def update(self, dt: float):
        if self._duration > 0:
            self._duration -= dt
            decay = self._duration / 0.25
            mag = int(self._intensity * max(0.0, decay))
            self.offset = (random.randint(-mag, mag), random.randint(-mag, mag))
        else:
            self._duration = 0
            self.offset = (0, 0)


# ---------------------------------------------------------------------------
# Impact flash
# ---------------------------------------------------------------------------

class ImpactFlash:
    def __init__(self):
        self._duration = 0.0
        self._color = (255, 255, 255)
        self._max_duration = 0.08

    def trigger(self, color: tuple = (255, 255, 255), duration: float = 0.08):
        self._color = color
        self._duration = duration
        self._max_duration = duration

    def update(self, dt: float):
        self._duration = max(0.0, self._duration - dt)

    def draw(self, surface: pygame.Surface):
        if self._duration <= 0:
            return
        alpha = int(200 * (self._duration / self._max_duration))
        flash = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        flash.fill((*self._color[:3], alpha))
        surface.blit(flash, (0, 0))
