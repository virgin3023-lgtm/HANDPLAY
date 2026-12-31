import time
import numpy as np
import pygame as pg

from games.fruit import Fruit
from games.gravity import Gravity

GAMES = {cls.name: cls for cls in (Fruit, Gravity)}


class Sounds:
    def __init__(self, volume):
        self.volume = volume
        self.clips = {}
        try:
            pg.mixer.init(frequency=22050, size=-16, channels=1, buffer=512, allowedchanges=0)
            rate = pg.mixer.get_init()[0]
            rng = np.random.default_rng(42)
            for name, start, end, duration, decay, noise in (
                    ("move", 520, 390, .075, 24, .00),
                    ("good", 620, 1080, .14, 14, .01),
                    ("cut", 1050, 250, .10, 22, .10),
                    ("combo", 740, 1320, .19, 10, .015),
                    ("bad", 190, 78, .23, 12, .08)):
                t = np.arange(int(rate * duration), dtype=np.float32) / rate
                phase = 2*np.pi*(start*t + (end-start)*t*t/(2*duration))
                envelope = np.exp(-t*decay) * np.minimum(1, t*180 + .08)
                tone = np.sin(phase) + .22*np.sin(phase*2.01)
                hiss = rng.standard_normal(t.size).astype(np.float32) * np.exp(-t*65)
                wave = np.clip((tone + noise*hiss) * envelope * 11200, -30000, 30000).astype(np.int16)
                self.clips[name] = pg.sndarray.make_sound(wave)
        except (pg.error, ValueError):
            pass

    def play(self, name):
        clip = self.clips.get(name)
        if clip:
            clip.set_volume(self.volume)
            clip.play()


class Sessions:
    def __init__(self, store, sounds):
        self.store = store
        self.sounds = sounds
        self.game = None
        self.saved = False

    def start(self, name):
        self.stop()
        self.game = GAMES[name](self.sounds.play)
        self.saved = False
        return self.game

    def save(self):
        if self.game and not self.saved:
            g = self.game
            self.store.session(g.name, g.score, g.elapsed, g.gestures, g.errors, g.recognition_errors)
            self.saved = True

    def stop(self):
        if self.game:
            self.save()
        self.game = None

    def tick(self, dt):
        if self.game:
            self.game.update(min(.05, max(0, dt)))
            if self.game.over:
                self.save()
