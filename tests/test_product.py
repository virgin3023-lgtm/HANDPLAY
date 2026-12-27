from pathlib import Path
from types import SimpleNamespace

import pygame as pg
from core.events import Frame, Hand, GestureEvent, Kind
from core.storage import Store
from core.session import Sessions
from games.fruit import Fruit, segment_hits
from games.gravity import Gravity
from games.base import W, H
from vision.replay import load_frames
from tools.make_replay import make_hand
from tutorial import Lesson


def event(kind, x=.5, y=.5):
    return GestureEvent(kind, "Right", x,y,0,0,1,1)


def tip(t, x, y):
    from vision.hand_position import palm_position
    points = make_hand(.5,.5)
    hand = Hand("Right", tuple(map(tuple, points)), 1)
    px, py = palm_position(hand)
    points = [[a+x-px,b+y-py,c] for a,b,c in points]
    return Frame(t, (Hand("Right", tuple(map(tuple,points)), 1),))


def test_statistics_persist_and_switch(tmp_path):
    path = tmp_path / "data.sqlite3"
    store = Store(path)
    sessions = Sessions(store, SimpleNamespace(play=lambda _: None))
    sessions.start("FRUIT SLASH")
    sessions.tick(.02)
    sessions.game.score = 123
    sessions.start("GRAVITY LAB")
    assert store.stats()[0][0] == 1
    sessions.stop()
    store.complete("GENERAL")
    store.close()
    store = Store(path)
    totals, best, records, tutorials = store.stats()
    assert totals[0] == 2 and best["FRUIT SLASH"] == 123
    assert "GENERAL" in tutorials and len(records["FRUIT SLASH"]) == 1
    store.reset_stats()
    assert store.stats()[0][0] == 0
    store.close()


def test_fruit_requires_crossing_motion():
    game = Fruit()
    game.items = [dict(x=480,y=270,r=25,bad=False,color=(1,2,3),vx=0,vy=0)]
    game.frame(tip(1,.4,.46))
    game.frame(tip(1.05,.4,.46))
    game.update(.05)
    assert game.score == 0
    game.frame(tip(1.10,.6,.46))
    game.frame(tip(1.13,.6,.46))
    for _ in range(12):
        game.update(.016)
    assert game.score == 10 and not game.items
    assert segment_hits((0,0),(10,0),(5,0),1)
    assert not segment_hits((0,0),(10,0),(5,4),1)


def test_gravity_capture_release_delivery():
    game = Gravity()
    game.frame(tip(1,.18+.64*150/W,.20+.52*150/H))
    game.event(event(Kind.PINCH))
    assert game.held == 0
    game.event(event(Kind.HAND_OPEN))
    assert game.held is None
    game.objects[0].update(x=850,y=370)
    game.update(.01)
    assert game.score == 100


def test_lesson_checks_gesture():
    lesson = Lesson("GRAVITY LAB")
    lesson.event(event(Kind.PINCH))
    assert lesson.ready
    lesson.advance()
    lesson.event(event(Kind.MOVE_RIGHT))
    assert not lesson.ready


def test_render_and_replay():
    pg.font.init()
    surface = pg.Surface((W,H))
    for game in (Fruit(), Gravity()):
        game.update(.016)
        game.draw(surface)
        game.over = True
        game.draw(surface)
    frames = load_frames(Path(__file__).parent / "fixtures" / "hand_motion.json")
    assert len(frames) == 120 and len(frames[0][1][0].points) == 21
