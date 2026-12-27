import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage
from core.events import Frame, Hand
from tools.make_replay import make_hand
import interface.window as window


def test_window_navigation_and_game_lifecycle(tmp_path, monkeypatch):
    monkeypatch.setattr(window, "data_path", lambda: tmp_path / "ui.sqlite3")
    app = QApplication.instance() or QApplication([])
    w = window.Window()
    w.show()
    app.processEvents()
    assert w.page == "Lesson"
    w.skip_lesson()
    for page in ("Home", "Games", "Tutorial", "Statistics", "Settings"):
        w.navigate(page)
        app.processEvents()
        assert not w.grab().isNull()
    w.camera_active = True
    image = QImage(16, 16, QImage.Format.Format_RGB888)
    hand = Hand("Right", tuple(map(tuple, make_hand(.5,.5))), 1)
    for name in window.GAMES:
        w.start_game(name)
        w.on_frame(Frame(1, (hand,)), image)
        w.tick()
        assert w.sessions.game.name == name
        w.navigate("Games")
    assert w.store.stats()[0][0] == len(window.GAMES)
    w.close()
    app.processEvents()
