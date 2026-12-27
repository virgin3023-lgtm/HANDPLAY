import json
import threading
import time
from pathlib import Path

from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage, QPainter, QColor
from core.events import Frame, Hand


def load_frames(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    frames = []
    previous = -1
    for row in data["frames"]:
        t = float(row["time"])
        if t < 0 or t <= previous:
            raise ValueError("Replay timestamps must increase")
        previous = t
        hands = []
        for hand in row["hands"]:
            points = tuple(tuple(float(v) for v in p) for p in hand["points"])
            if len(points) != 21 or any(len(p) != 3 for p in points):
                raise ValueError("Each hand must have 21 XYZ points")
            hands.append(Hand(str(hand["id"]), points, float(hand.get("confidence", 1))))
        frames.append((t, tuple(hands)))
    if not frames:
        raise ValueError("Replay contains no frames")
    return frames


class ReplayWorker(QThread):
    frame_ready = Signal(object, object)
    status = Signal(str)

    def __init__(self, path, parent=None):
        super().__init__(parent)
        self.path = path
        self.stop_event = threading.Event()

    def stop(self):
        self.stop_event.set()

    def run(self):
        try:
            frames = load_frames(self.path)
            self.status.emit("Камера активна")
            period = max(.04, frames[-1][0] + .04)
            start = time.monotonic()
            cycle = 0
            while not self.stop_event.is_set():
                for t, hands in frames:
                    due = start + cycle*period + t
                    if self.stop_event.wait(max(0, due-time.monotonic())):
                        return
                    image = QImage(320, 180, QImage.Format.Format_RGB888)
                    image.fill(QColor("#142339"))
                    p = QPainter(image)
                    p.setPen(QColor("#55efbf"))
                    p.drawText(8, 18, "REPLAY")
                    p.setBrush(QColor("#55efbf"))
                    for hand in hands:
                        for x,y,_ in hand.points:
                            p.drawEllipse(int(x*320)-2, int(y*180)-2, 4, 4)
                    p.end()
                    self.frame_ready.emit(Frame(due, hands), image)
                cycle += 1
        except Exception as exc:
            self.status.emit("Replay: " + str(exc))
