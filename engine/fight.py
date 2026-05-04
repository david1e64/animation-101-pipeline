"""
Fight choreography data model + scripted Yaniv vs Or sequence.
"""
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Beat:
    time: float           # seconds from fight start
    actor: str            # "yaniv" or "or"
    action: str           # animation name to play
    target_hp: int = -1   # if >= 0, snap opponent's HP to this value
    sfx: str = ""         # reserved for future sound


class FightScript:
    def __init__(self, beats: list):
        self.beats = sorted(beats, key=lambda b: b.time)
        self._cursor = 0

    def poll(self, elapsed: float) -> list:
        fired = []
        while self._cursor < len(self.beats) and self.beats[self._cursor].time <= elapsed:
            fired.append(self.beats[self._cursor])
            self._cursor += 1
        return fired

    def done(self) -> bool:
        return self._cursor >= len(self.beats)


def yaniv_vs_or(duration: float = 28.0) -> tuple:
    """
    Returns (beats_list, duration).
    Full scripted Yaniv vs Or fight, choreographed beat-by-beat.
    """
    b = Beat
    beats = [
        # ── Opening staredown ─────────────────────────────────────────────────
        b(0.0,  "yaniv", "idle"),
        b(0.0,  "or",    "idle"),
        b(1.2,  "yaniv", "walk"),
        b(1.2,  "or",    "walk"),
        b(2.8,  "yaniv", "idle"),
        b(2.8,  "or",    "idle"),

        # ── Yaniv opens with dash+attack ──────────────────────────────────────
        b(3.5,  "yaniv", "dash"),
        b(4.0,  "yaniv", "attack"),
        b(4.3,  "or",    "hit",    target_hp=78),

        b(5.2,  "yaniv", "idle"),
        b(5.2,  "or",    "idle"),

        # ── Or counter-attacks ────────────────────────────────────────────────
        b(5.8,  "or",    "dash"),
        b(6.2,  "or",    "attack"),
        b(6.5,  "yaniv", "hit",    target_hp=82),

        b(7.4,  "or",    "idle"),
        b(7.4,  "yaniv", "idle"),

        # ── Yaniv special — depth charge ──────────────────────────────────────
        b(8.0,  "yaniv", "special"),
        b(8.8,  "or",    "hit",    target_hp=55),
        b(9.1,  "or",    "hit",    target_hp=48),

        b(9.8,  "yaniv", "idle"),
        b(9.8,  "or",    "walk"),
        b(10.5, "or",    "idle"),

        # ── Or's counter-special — authority beam ─────────────────────────────
        b(11.2, "or",    "special"),
        b(12.0, "yaniv", "hit",    target_hp=55),
        b(12.4, "yaniv", "hit",    target_hp=40),

        b(13.0, "or",    "idle"),
        b(13.0, "yaniv", "walk"),
        b(13.6, "yaniv", "idle"),

        # ── Yaniv final combo ─────────────────────────────────────────────────
        b(14.2, "yaniv", "dash"),
        b(14.6, "yaniv", "attack"),
        b(15.0, "or",    "hit",    target_hp=25),

        b(15.8, "yaniv", "special"),
        b(16.5, "or",    "hit",    target_hp=6),

        # ── Finishing blow ────────────────────────────────────────────────────
        b(17.2, "yaniv", "attack"),
        b(17.8, "or",    "death",  target_hp=0),

        # ── Victory ───────────────────────────────────────────────────────────
        b(19.8, "yaniv", "victory"),
    ]

    return beats, duration
