import math
import pygame as pg

from core.events import Kind
from games.base import Game, W, H, BG, MINT, PINK, GOLD, BLUE, label, glow, grid_background


class Gravity(Game):
    name = "GRAVITY LAB"

    def __init__(self, sound=lambda _: None):
        super().__init__(sound)
        self.level = 1
        self.held = None
        self.pinch = False
        self.velocity = (0, 0)
        self.objects = []
        self.delivered = 0
        self.dwell_time = 0
        self.dwell_item = None
        self.grab_cooldown = 0
        self.total_levels = 15
        self.load_level()

    def load_level(self):
        self.held = None
        self.pinch = False
        self.delivered = 0
        self.objects = [dict(x=150 + (i % 2)*80, y=150 + (i//2)*90, vx=0., vy=0., r=19)
                        for i in range(min(2 + self.level, 8))]
        self.walls = [(450, 120, 35, 220)] if self.level == 1 else [
            (390, 105, 30, 190), (550, 285, 30, 180)]
        if self.level >= 3:
            self.walls.append((690, 105, 25, 170))
        if self.level >= 5:
            self.walls = [(330, 100, 26, 155), (480, 300, 28, 180), (660, 105, 26, 160)]
        if self.level >= 9:
            self.walls.append((755, 245, 24, 95))
        self.fixed_walls = self.walls.copy()
        self.dwell_time = 0
        self.dwell_item = None
        self.grab_cooldown = 0

    def event(self, e):
        super().event(e)
        if self.over:
            return
        if self.relaxed:
            return
        if e.kind == Kind.PINCH:
            self.pinch = True
            if self.pointer:
                near = [(math.dist(self.pointer, (o["x"], o["y"])), i) for i, o in enumerate(self.objects)]
                if near and min(near)[0] < 110:
                    self.held = min(near)[1]
                    self.sound("move")
        elif e.kind in (Kind.HAND_OPEN, Kind.HAND_CLOSED, Kind.HAND_LOST):
            self.pinch = False
            if self.held is not None and self.held < len(self.objects):
                self.objects[self.held]["vx"], self.objects[self.held]["vy"] = self.velocity
            self.held = None

    def tracking_lost(self):
        # A dropped detection must never throw a core across the board.
        if self.held is not None and self.held < len(self.objects):
            self.objects[self.held]["vx"] = 0
            self.objects[self.held]["vy"] = 0
        self.held = None
        self.pinch = False
        self.dwell_time = 0
        self.dwell_item = None

    def update(self, dt):
        if self.over or dt <= 0:
            return
        super().update(dt)
        self.grab_cooldown = max(0, self.grab_cooldown - dt)
        if self.level >= 10:
            # A moving barrier leaves space above and below for the cores.
            gate_y = int(185 + 65 * math.sin(self.elapsed * (.7 + self.level*.035)))
            self.walls = self.fixed_walls + [(440, gate_y, 25, 85)]
        if self.relaxed and self.pointer:
            if self.held is not None:
                if self.pointer[0] > 810 and self.pointer[1] > 300:
                    self.dwell_time += dt
                    if self.dwell_time > .25:
                        self.objects[self.held]["vx"] = 0
                        self.objects[self.held]["vy"] = 0
                        self.held = None
                        self.dwell_time = 0
                        self.dwell_item = None
                        self.grab_cooldown = .65
                else:
                    self.dwell_time = 0
            else:
                near = [(math.dist(self.pointer, (o["x"],o["y"])), i) for i,o in enumerate(self.objects)]
                candidate = min(near)[1] if near and min(near)[0] < 110 and not self.grab_cooldown else None
                self.dwell_time = self.dwell_time + dt if candidate is not None and candidate == self.dwell_item else 0
                self.dwell_item = candidate
                if candidate is not None and self.dwell_time >= .22:
                    self.held = candidate
                    self.dwell_time = 0
                    self.sound("move")
        for i, o in enumerate(self.objects[:]):
            if self.held == i and self.pointer:
                ox, oy = o["x"], o["y"]
                blend = 1 - math.exp(-dt * 16)
                o["x"] += (self.pointer[0] - ox) * blend
                o["y"] += (self.pointer[1] - oy) * blend
                self.velocity = (max(-600, min(600, (o["x"]-ox)/dt)), max(-600, min(600, (o["y"]-oy)/dt)))
            else:
                o["vy"] += (45 if self.relaxed else 125) * dt
                if self.level >= 7:
                    o["vx"] += math.sin(self.elapsed * (1+self.level*.08)) * (20+self.level*3) * dt
                o["vx"] *= max(0, 1 - .5*dt)
                o["x"] += o["vx"]*dt
                o["y"] += o["vy"]*dt
            r = o["r"]
            if o["x"] < r or o["x"] > W-r:
                o["x"] = max(r, min(W-r, o["x"]))
                o["vx"] *= -.55
            if o["y"] < 42+r or o["y"] > H-r:
                o["y"] = max(42+r, min(H-r, o["y"]))
                o["vy"] *= -.5
            for x, y, w, h in self.walls:
                cx, cy = max(x, min(x+w, o["x"])), max(y, min(y+h, o["y"]))
                if math.hypot(o["x"]-cx, o["y"]-cy) < r:
                    if abs(o["x"]-cx) >= abs(o["y"]-cy):
                        o["x"] = x-r if o["x"] < x+w/2 else x+w+r
                        o["vx"] *= -.5
                    else:
                        o["y"] = y-r if o["y"] < y+h/2 else y+h+r
                        o["vy"] *= -.5
        # Delivery happens on release inside the receiving zone.
        for i in range(len(self.objects)-1, -1, -1):
            o = self.objects[i]
            if i != self.held and o["x"] > 810 and o["y"] > 300:
                self.objects.pop(i)
                if self.held is not None and self.held > i:
                    self.held -= 1
                self.score += 100 * self.level
                self.delivered += 1
                self.sound("good")
        if not self.objects:
            if self.level >= self.total_levels:
                self.over = True
            else:
                self.level += 1
                self.load_level()

    def draw(self, s):
        s.blit(grid_background(32), (0, 0))
        pg.draw.rect(s, (24, 68, 61), (810, 300, 150, 190), border_radius=12)
        pg.draw.rect(s, MINT, (810, 300, 150, 190), 2, border_radius=12)
        label(s, "RECEIVER", (824, 310), 20, MINT)
        for wall in self.walls:
            pg.draw.rect(s, (65, 81, 117), wall, border_radius=5)
            pg.draw.rect(s, BLUE, wall, 2, border_radius=5)
        for i, o in enumerate(self.objects):
            glow(s, GOLD if self.held == i else BLUE, (int(o["x"]), int(o["y"])), o["r"]+8)
        if self.pointer:
            pg.draw.circle(s, MINT, tuple(map(int, self.pointer)), 15, 2)
        self.hud(s, f"LEVEL {self.level}/{self.total_levels}")
        self.finish_draw(s)
