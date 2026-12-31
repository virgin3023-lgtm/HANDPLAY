import math
import random
from functools import lru_cache
import pygame as pg

from games.base import Game, W, H, BG, MINT, PINK, GOLD, BLUE, label, grid_background


def segment_hits(a, b, center, radius):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dy * dy
    u = max(0, min(1, ((center[0]-a[0])*dx + (center[1]-a[1])*dy) / length)) if length else 0
    return (a[0] + u*dx - center[0])**2 + (a[1] + u*dy - center[1])**2 <= radius**2


@lru_cache(maxsize=128)
def fruit_sprite(color, radius, bad):
    pad = 8
    side = radius*2 + pad*2
    sprite = pg.Surface((side, side), pg.SRCALPHA)
    center = (radius+pad, radius+pad)
    shade = tuple(channel//4 for channel in color)
    pg.draw.circle(sprite, shade, (center[0], center[1]+4), radius+4)
    pg.draw.circle(sprite, color, center, radius)
    pg.draw.circle(sprite, tuple(min(255, c+22) for c in color), center, radius, 2)
    if bad:
        dark = (24, 27, 38)
        pg.draw.line(sprite, dark, (center[0]-radius//2, center[1]-radius//2),
                     (center[0]+radius//2, center[1]+radius//2), 6)
        pg.draw.line(sprite, dark, (center[0]+radius//2, center[1]-radius//2),
                     (center[0]-radius//2, center[1]+radius//2), 6)
        pg.draw.circle(sprite, (250, 229, 220), center, max(3, radius//9), 2)
    else:
        pg.draw.ellipse(sprite, (255, 246, 232),
                        (center[0]-radius//2, center[1]-radius//2,
                         max(5, radius//3), max(8, radius//2)))
        pg.draw.ellipse(sprite, (94, 215, 208),
                        (center[0]+2, center[1]-radius-8, 18, 9))
        pg.draw.line(sprite, (25, 40, 58),
                     (center[0]+5, center[1]-radius+2),
                     (center[0]+12, center[1]-radius+7), 2)
    return sprite


class Fruit(Game):
    name = "FRUIT SLASH"

    def __init__(self, sound=lambda _: None):
        super().__init__(sound)
        self.rng = random.Random()
        self.items = []
        self.particles = []
        self.trail = []
        self.spawn = 0.4
        self.combo = 0
        self.last_hit = -10
        self.misses = 0
        self.dwell = {}
        self.level = 1
        self.collected = 0
        self.total_levels = 12
        self.spawn_zones = []
        self.cut_count = 0
        self.rings = []

    def control_position(self, hand):
        # Fruit Slash follows the index fingertip so the player slices with a point.
        return hand.points[8][0], hand.points[8][1]

    def spawn_x(self):
        if not self.spawn_zones:
            self.spawn_zones = list(range(5))
            self.rng.shuffle(self.spawn_zones)
        zone = self.spawn_zones.pop()
        return self.rng.uniform(100 + zone * (W-200)/5, 100 + (zone+1) * (W-200)/5)

    @property
    def goal(self):
        return 5 + self.level * 2

    def collect(self):
        self.collected += 1
        if self.collected >= self.goal:
            if self.level >= self.total_levels:
                self.over = True
            else:
                self.level += 1
                self.collected = 0
                self.misses = 0
                self.sound("good")

    def frame(self, frame):
        super().frame(frame)
        if self.pointer_reset or self.pointer is None:
            self.trail.clear()

    def cut(self, a, p, dt):
        if not a or not p or dt <= 0 or math.dist(a, p) / dt <= 55:
            return
        self.trail.append((a, p, self.elapsed))
        for item in self.items[:]:
            if not segment_hits(a, p, (item["x"], item["y"]), item["r"] + 8):
                continue
            self.items.remove(item)
            if item["bad"]:
                self.errors += 1
                self.score = max(0, self.score - 50)
                self.combo = 0
                self.sound("bad")
                continue
            self.combo = self.combo + 1 if self.elapsed - self.last_hit < .85 else 1
            self.last_hit = self.elapsed
            self.cut_count += 1
            self.rings.append([item["x"], item["y"], 0.0, item["color"]])
            self.score += 10 * min(self.combo, 5)
            self.collect()
            self.sound("combo" if self.combo >= 3 else "cut")
            for _ in range(12):
                self.particles.append([item["x"], item["y"], self.rng.uniform(-180, 180),
                                       self.rng.uniform(-230, 30), .55, item["color"]])

    def update(self, dt):
        if self.over:
            return
        previous = self.pointer
        super().update(dt)
        self.cut(previous, self.pointer, dt)
        self.trail = [part for part in self.trail if self.elapsed - part[2] < .16]
        self.spawn -= dt
        if self.spawn <= 0:
            for _ in range(self.rng.choice((1, 1, 2, min(3, 1+self.level//4)))):
                x = self.spawn_x()
                self.items.append(dict(x=x, y=H+30, vx=self.rng.uniform(-24, 24),
                    vy=self.rng.uniform(-525, -465) - min(45, self.level*3),
                    r=self.rng.randint(36, 46) if self.relaxed else self.rng.randint(29, 39),
                    bad=self.rng.random() < min(.24, .06+self.level*.015), color=self.rng.choice((MINT, GOLD, PINK, BLUE))))
            self.spawn = max(.8, 1.75 - self.level*.07)
        for item in self.items[:]:
            item["vy"] += 400 * dt
            item["x"] += item["vx"] * dt
            item["y"] += item["vy"] * dt
            if item["y"] > H + 65 and item["vy"] > 0:
                self.items.remove(item)
                if not item["bad"]:
                    self.misses += 1
                    if self.misses >= 8:
                        self.over = True
        for p in self.particles[:]:
            p[0] += p[2]*dt
            p[1] += p[3]*dt
            p[3] += 420*dt
            p[4] -= dt
            if p[4] <= 0:
                self.particles.remove(p)
        for ring in self.rings:
            ring[2] += dt
        self.rings = [ring for ring in self.rings if ring[2] < .28]

    def draw(self, s):
        s.blit(grid_background(48), (0, 0))
        for item in self.items:
            x, y, r = int(item["x"]), int(item["y"]), item["r"]
            color = PINK if item["bad"] else item["color"]
            sprite = fruit_sprite(color, r, item["bad"])
            s.blit(sprite, sprite.get_rect(center=(x, y)))
        for x, y, age, color in self.rings:
            progress = age / .28
            radius = int(10 + 64*progress)
            ring_color = tuple(int(c*(1-.65*progress)) for c in color)
            pg.draw.circle(s, ring_color, (int(x), int(y)), radius,
                           max(1, int(5*(1-progress))))
        live_trail = [(a, b, age) for a, b, age in self.trail if self.elapsed - age < .16]
        for a, b, age in live_trail:
            age_ratio = max(0.0, min(1.0, 1 - (self.elapsed - age)/.16))
            width = max(2, int(13 * age_ratio))
            pg.draw.line(s, (25, 40, 58), a, b, width + 8)
            pg.draw.line(s, (71, 161, 168), a, b, width + 2)
            pg.draw.line(s, (223, 255, 253), a, b, max(2, width // 3))
        self.trail = [(a, b, age) for a, b, age in self.trail if self.elapsed - age < .16][-12:]
        for x, y, _, _, life, color in self.particles:
            pg.draw.circle(s, color, (int(x), int(y)), max(2, int(life*10)))
        if self.pointer:
            pos = tuple(map(int, self.pointer))
            pg.draw.circle(s, (25, 40, 58), pos, 16, 5)
            pg.draw.circle(s, (94, 215, 208), pos, 11, 3)
            pg.draw.circle(s, (242, 255, 255), pos, 4)
            pg.draw.line(s, (242, 255, 255), (pos[0]-19,pos[1]), (pos[0]-13,pos[1]), 2)
            pg.draw.line(s, (242, 255, 255), (pos[0]+13,pos[1]), (pos[0]+19,pos[1]), 2)
            pg.draw.line(s, (242, 255, 255), (pos[0],pos[1]-19), (pos[0],pos[1]-13), 2)
            pg.draw.line(s, (242, 255, 255), (pos[0],pos[1]+13), (pos[0],pos[1]+19), 2)
        self.hud(s, f"LEVEL {self.level}/{self.total_levels}   {self.collected}/{self.goal}")
        if self.combo > 1:
            label(s, f"COMBO x{self.combo}", (W//2-65, 12), 22, GOLD)
        label(s, "POINT WITH YOUR INDEX FINGER  /  SWIPE THROUGH FRUIT", (18, H-26), 17, MUTED)
        self.finish_draw(s)
