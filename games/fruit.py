import math
import random
import pygame as pg

from games.base import Game, W, H, BG, MINT, PINK, GOLD, BLUE, label, grid_background


def segment_hits(a, b, center, radius):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dy * dy
    u = max(0, min(1, ((center[0]-a[0])*dx + (center[1]-a[1])*dy) / length)) if length else 0
    return (a[0] + u*dx - center[0])**2 + (a[1] + u*dy - center[1])**2 <= radius**2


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
        if not a or not p or dt <= 0 or math.dist(a, p) / dt <= 75:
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
            self.score += 10 * min(self.combo, 5)
            self.collect()
            self.sound("good")
            for _ in range(12):
                self.particles.append([item["x"], item["y"], self.rng.uniform(-180, 180),
                                       self.rng.uniform(-230, 30), .55, item["color"]])

    def update(self, dt):
        if self.over:
            return
        previous = self.pointer
        super().update(dt)
        if not self.relaxed:
            self.cut(previous, self.pointer, dt)
        elif self.pointer:
            for item in self.items[:]:
                key = id(item)
                inside = math.dist(self.pointer, (item["x"], item["y"])) < item["r"] + 22
                self.dwell[key] = self.dwell.get(key, 0) + dt if inside else 0
                if self.dwell[key] >= .32:
                    self.items.remove(item)
                    self.dwell.pop(key, None)
                    if item["bad"]:
                        self.errors += 1
                        self.combo = 0
                        self.score = max(0, self.score-50)
                    else:
                        self.score += 10
                        self.collect()
                    self.sound("bad" if item["bad"] else "good")
            self.dwell = {id(o): self.dwell.get(id(o), 0) for o in self.items}
        self.trail = [part for part in self.trail if self.elapsed - part[2] < .12]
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

    def draw(self, s):
        s.blit(grid_background(40), (0, 0))
        for item in self.items:
            x, y, r = int(item["x"]), int(item["y"]), item["r"]
            color = PINK if item["bad"] else item["color"]
            pg.draw.circle(s, tuple(c//3 for c in color), (x, y), r+5)
            pg.draw.circle(s, color, (x, y), r)
            if item["bad"]:
                pg.draw.line(s, BG, (x-r//2, y-r//2), (x+r//2, y+r//2), 5)
                pg.draw.line(s, BG, (x+r//2, y-r//2), (x-r//2, y+r//2), 5)
            else:
                pg.draw.circle(s, (236, 250, 255), (x-r//3, y-r//3), max(3, r//5))
                pg.draw.ellipse(s, MINT, (x, y-r-9, 17, 8))
        for a, b, _ in self.trail[-8:]:
            pg.draw.line(s, MINT, a, b, 4)
        self.trail = self.trail[-8:]
        for x, y, _, _, life, color in self.particles:
            pg.draw.circle(s, color, (int(x), int(y)), max(2, int(life*10)))
        if self.pointer:
            pos = tuple(map(int, self.pointer))
            pg.draw.circle(s, (12, 16, 22), pos, 12, 4)
            pg.draw.circle(s, (235, 239, 230), pos, 10, 2)
            pg.draw.circle(s, (235, 239, 230), pos, 2)
        self.hud(s, f"LV {self.level}/{self.total_levels}  {self.collected}/{self.goal}")
        self.finish_draw(s)
