from collections import deque
from dataclasses import dataclass, field
from math import hypot

from core.events import Frame, GestureEvent, Kind


def distance(a, b):
    return hypot(a[0] - b[0], a[1] - b[1])


@dataclass
class Track:
    x: float
    y: float
    last_seen: float
    history: deque = field(default_factory=deque)
    state: Kind | None = None
    last_motion: float = -100
    last_swipe: float = -100


class GestureEngine:
    """Coordinates are normalized in the displayed camera orientation."""

    def __init__(self, sensitivity=1.0, smoothing=0.55):
        self.tracks: dict[str, Track] = {}
        self.rejections = 0
        self.configure(sensitivity, smoothing)

    def configure(self, sensitivity, smoothing):
        self.sensitivity = max(0.5, min(2.0, sensitivity))
        self.smoothing = max(0.0, min(0.9, smoothing))

    def reset(self):
        self.tracks.clear()

    def process(self, frame: Frame) -> list[GestureEvent]:
        t = frame.timestamp
        out = []
        seen = set()
        for hand in frame.hands:
            if len(hand.points) != 21 or hand.identity in seen:
                self.rejections += 1
                continue
            seen.add(hand.identity)
            p = hand.points
            raw_x = sum(p[i][0] for i in (0, 5, 9, 13, 17)) / 5
            raw_y = sum(p[i][1] for i in (0, 5, 9, 13, 17)) / 5
            track = self.tracks.get(hand.identity)
            if track is None:
                track = Track(raw_x, raw_y, t)
                self.tracks[hand.identity] = track
                out.append(GestureEvent(Kind.HAND_DETECTED, hand.identity, raw_x, raw_y, 0, 0, hand.confidence, t))
            elif t <= track.last_seen:
                continue
            else:
                dt = t - track.last_seen
                if dt > 0.18:
                    track.history.clear()
                    track.x, track.y = raw_x, raw_y
                else:
                    # Limit isolated jumps before applying exponential smoothing.
                    dx, dy = raw_x - track.x, raw_y - track.y
                    length = hypot(dx, dy)
                    if length > max(.22, 5 * dt):
                        self.rejections += 1
                        limit = max(0.035, 2.8 * dt)
                        scale = min(1.0, limit / length) if length else 1.0
                    else:
                        scale = 1.0
                    # Preserve the configured response across different camera rates.
                    alpha = 1 - self.smoothing ** (dt * 30)
                    track.x += dx * scale * alpha
                    track.y += dy * scale * alpha
            track.last_seen = t
            track.history.append((t, track.x, track.y))
            while len(track.history) > 2 and t - track.history[0][0] > 0.22:
                track.history.popleft()
            old_t, old_x, old_y = track.history[0]
            dt = max(t - old_t, 0.001)
            dx, dy = track.x - old_x, track.y - old_y
            vx, vy = dx / dt, dy / dt

            def emit(kind):
                out.append(GestureEvent(kind, hand.identity, track.x, track.y, vx, vy, hand.confidence, t))

            palm = max(distance(p[0], p[9]), 0.025)
            pinch_ratio = distance(p[4], p[8]) / palm
            extended = sum(distance(p[tip], p[0]) > distance(p[base], p[0]) * 1.13
                           for tip, base in ((8,  PIP_INDEX), (12, 10), (16, 14), (20, 18)))
            if pinch_ratio < (0.42 if track.state == Kind.PINCH else 0.30):
                state = Kind.PINCH
            elif extended >= 3:
                state = Kind.HAND_OPEN
            elif extended <= 1:
                state = Kind.HAND_CLOSED
            else:
                state = None
            if state != track.state:
                previous = track.state
                track.state = state
                if state:
                    emit(state)
                elif previous == Kind.PINCH:
                    emit(Kind.HAND_OPEN)
            threshold = 0.055 / self.sensitivity
            if dt >= 0.065 and hypot(dx, dy) >= threshold:
                horizontal = abs(dx) >= abs(dy)
                if horizontal:
                    move, swipe = (Kind.MOVE_RIGHT, Kind.SWIPE_RIGHT) if dx > 0 else (Kind.MOVE_LEFT, Kind.SWIPE_LEFT)
                else:
                    move, swipe = (Kind.MOVE_DOWN, Kind.SWIPE_DOWN) if dy > 0 else (Kind.MOVE_UP, Kind.SWIPE_UP)
                if t - track.last_motion >= 0.25:
                    emit(move)
                    track.last_motion = t
                if hypot(vx, vy) > 0.7 / self.sensitivity and t - track.last_swipe >= 0.55:
                    emit(swipe)
                    track.last_swipe = t
        for key, track in list(self.tracks.items()):
            if key not in seen and t - track.last_seen > 0.35:
                out.append(GestureEvent(Kind.HAND_LOST, key, track.x, track.y, 0, 0, 0, t))
                del self.tracks[key]
        return out


PIP_INDEX = 6
