import math
from functools import lru_cache
import pygame as pg

from core.events import Kind
from games.pointer import Pointer
from vision.control_space import screen_point
from vision.hand_position import palm_position

W, H = 960, 540
BG = (16, 19, 28)
INK = (240, 241, 245)
MUTED = (169, 175, 192)
MINT = (94, 215, 208)
BLUE = (126, 151, 218)
PINK = (255, 118, 94)
GOLD = (255, 181, 107)


@lru_cache(maxsize=24)
def game_font(size):
    return pg.font.Font(None, size)


@lru_cache(maxsize=256)
def text_image(text, size, color):
    return game_font(size).render(text, True, color)


def label(surface, text, pos, size=22, color=INK):
    surface.blit(text_image(str(text), size, color), pos)


@lru_cache(maxsize=4)
def grid_background(step):
    surface = pg.Surface((W, H))
    surface.fill(BG)
    for x in range(0, W, step):
        pg.draw.line(surface, (30, 37, 54), (x, 44), (x, H))
    for y in range(42, H, step):
        pg.draw.line(surface, (30, 37, 54), (0, y), (W, y))
    return surface


@lru_cache(maxsize=32)
def glow_sprite(color, radius):
    radius = max(2, int(radius))
    sprite = pg.Surface((radius*2+2, radius*2+2), pg.SRCALPHA)
    center = (radius+1, radius+1)
    for r in range(radius, 0, -4):
        intensity = 0.12 + 0.65 * (1 - r / radius)
        c = tuple(int(v * intensity) for v in color)
        pg.draw.circle(sprite, c, center, r)
    pg.draw.circle(sprite, color, center, max(2, radius // 4))
    return sprite


def glow(surface, color, center, radius):
    sprite = glow_sprite(color, int(radius))
    surface.blit(sprite, sprite.get_rect(center=center))


class Game:
    name = ""

    def __init__(self, sound=lambda _: None):
        self.sound = sound
        self.score = 0
        self.elapsed = 0.0
        self.gestures = 0
        self.errors = 0
        self.recognition_errors = 0
        self.over = False
        self.pointer = None
        self.pointer_smoothing = .35
        self.pointer_hand = None
        self.pointer_time = None
        self.pointer_reset = True
        self.cursor = Pointer()
        self.relaxed = False
        self.map_point = screen_point

    def frame(self, frame):
        self.pointer_reset = True
        if not frame.hands:
            # Brief dropouts should not teleport the cursor on reacquisition.
            if self.pointer_time is not None and 0 <= frame.timestamp - self.pointer_time <= .14:
                self.cursor.target = self.cursor.position
                return
            if self.pointer_hand is not None:
                self.tracking_lost()
            self.pointer = self.pointer_hand = self.pointer_time = None
            self.cursor = Pointer()
            return
        # Keep the active hand until it disappears, even if detection order changes.
        hand = next((h for h in frame.hands if h.identity == self.pointer_hand), frame.hands[0])
        if self.pointer_hand is not None and hand.identity != self.pointer_hand:
            self.tracking_lost()
        # A smaller control area lets the player reach screen edges comfortably.
        x, y = self.control_position(hand)
        nx, ny = self.map_point(x, y)
        raw = (nx * W, ny * H)
        self.cursor.observe(raw, hand.identity, frame.timestamp)
        self.pointer_reset = self.cursor.reset
        self.pointer = self.cursor.position
        self.pointer_hand = hand.identity
        self.pointer_time = frame.timestamp

    def control_position(self, hand):
        """Position used for gameplay; subclasses can choose a specific landmark."""
        return palm_position(hand)

    def tracking_lost(self):
        """Release game-specific interactions when the active hand disappears."""

    def event(self, event):
        if self.over:
            return
        if event.kind not in (Kind.HAND_DETECTED, Kind.HAND_LOST):
            self.gestures += 1

    def update(self, dt):
        if not self.over:
            self.elapsed += dt
            self.pointer = self.cursor.advance(dt, self.pointer_smoothing)

    def draw(self, surface):
        surface.fill(BG)

    def hud(self, surface, extra=""):
        pg.draw.rect(surface, (23, 27, 40), (0, 0, W, 44))
        pg.draw.line(surface, (50, 56, 76), (0, 43), (W, 43), 1)
        label(surface, f"SCORE  {self.score}", (18, 11), 24, MINT)
        label(surface, extra, (W - 220, 11), 22, MUTED)

    def finish_draw(self, surface):
        if self.over:
            shade = pg.Surface((W, H), pg.SRCALPHA)
            shade.fill((8, 12, 24, 195))
            surface.blit(shade, (0, 0))
            label(surface, "SESSION COMPLETE", (330, 220), 44, MINT)
            label(surface, f"Score: {self.score}  |  Use Restart or return to Games", (270, 275), 25)
