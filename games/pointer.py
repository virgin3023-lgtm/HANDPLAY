import math


class Pointer:
    """Time-based cursor with a dead zone and bounded motion."""
    def __init__(self):
        self.position = None
        self.target = None
        self.hand = None
        self.pending = None
        self.last_seen = None
        self.reset = True

    def observe(self, point, hand, timestamp):
        self.reset = False
        if self.hand != hand or self.last_seen is None or timestamp-self.last_seen > .3:
            self.position = self.target = point
            self.pending = None
            self.reset = True
        elif self.target is not None and math.dist(point, self.target) > 240:
            # A large jump must be confirmed by a second nearby observation.
            if self.pending is None or math.dist(point, self.pending) > 220:
                self.pending = point
            else:
                self.target = point
                self.pending = None
        else:
            self.target = point
            self.pending = None
        self.hand = hand
        self.last_seen = timestamp

    def advance(self, dt, smoothing):
        if self.position is None or self.target is None:
            return self.position
        dx = self.target[0] - self.position[0]
        dy = self.target[1] - self.position[1]
        distance = math.hypot(dx, dy)
        if distance <= 3:
            return self.position
        # Follow fast deliberate movement with less filtering.
        tau = (.025 + .12 * max(0, min(.9, smoothing))) / (1 + distance/180)
        step = min(distance * (1-math.exp(-max(0, dt)/tau)), 2400 * max(0, dt))
        self.position = (self.position[0] + dx*step/distance, self.position[1] + dy*step/distance)
        return self.position
