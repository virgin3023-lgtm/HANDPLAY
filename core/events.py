from dataclasses import dataclass
from enum import Enum


class Kind(str, Enum):
    HAND_DETECTED = "HAND_DETECTED"
    HAND_LOST = "HAND_LOST"
    MOVE_LEFT = "MOVE_LEFT"
    MOVE_RIGHT = "MOVE_RIGHT"
    MOVE_UP = "MOVE_UP"
    MOVE_DOWN = "MOVE_DOWN"
    HAND_OPEN = "HAND_OPEN"
    HAND_CLOSED = "HAND_CLOSED"
    PINCH = "PINCH"
    SWIPE_LEFT = "SWIPE_LEFT"
    SWIPE_RIGHT = "SWIPE_RIGHT"
    SWIPE_UP = "SWIPE_UP"
    SWIPE_DOWN = "SWIPE_DOWN"


@dataclass(frozen=True)
class GestureEvent:
    kind: Kind
    hand: str
    x: float
    y: float
    vx: float
    vy: float
    confidence: float
    timestamp: float


@dataclass(frozen=True)
class Hand:
    identity: str
    points: tuple[tuple[float, float, float], ...]
    confidence: float


@dataclass(frozen=True)
class Frame:
    timestamp: float
    hands: tuple[Hand, ...]
