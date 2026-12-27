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
            for name, hz, duration in (("move", 440, .07), ("good", 740, .16), ("bad", 170, .24)):
                t = np.arange(int(rate * duration)) / rate
                wave = (np.sin(2*np.pi*hz*t) * np.exp(-t*18) * 9500).astype(np.int16)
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
