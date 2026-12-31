import math


class Pointer:
    """Damped hand cursor with short-horizon velocity prediction."""
    def __init__(self):
        self.position = None
        self.target = None
        self.filtered = None
        self.velocity = (0.0, 0.0)
        self.hand = None
        self.pending = None
        self.last_seen = None
        self.reset = True

    def observe(self, point, hand, timestamp):
        self.reset = False
        if self.hand != hand or self.last_seen is None or timestamp-self.last_seen > .3:
            self.position = self.target = point
            self.filtered = point
            self.velocity = (0.0, 0.0)
            self.pending = None
            self.reset = True
        elif self.target is not None and math.dist(point, self.target) > 240:
            # A large jump must be confirmed by a second nearby observation.
            if self.pending is None or math.dist(point, self.pending) > 220:
                self.pending = point
            else:
                self.filtered = self.target = point
                self.velocity = (0.0, 0.0)
                self.pending = None
        else:
            dt = max(.001, min(.12, timestamp - self.last_seen))
            dx, dy = point[0] - self.filtered[0], point[1] - self.filtered[1]
            distance = math.hypot(dx, dy)
            if distance < 2.6:
                # Ignore sub-pixel landmark tremor; bleed velocity away at rest.
                decay = math.exp(-dt / .075)
                self.velocity = (self.velocity[0]*decay, self.velocity[1]*decay)
            else:
                alpha = 1 - math.exp(-dt / .045)
                next_point = (self.filtered[0] + dx*alpha, self.filtered[1] + dy*alpha)
                measured = ((next_point[0]-self.filtered[0])/dt,
                            (next_point[1]-self.filtered[1])/dt)
                speed = math.hypot(*measured)
                if speed > 3200:
                    scale = 3200 / speed
                    measured = (measured[0]*scale, measured[1]*scale)
                velocity_alpha = 1 - math.exp(-dt / .075)
                self.velocity = (self.velocity[0]*(1-velocity_alpha)+measured[0]*velocity_alpha,
                                 self.velocity[1]*(1-velocity_alpha)+measured[1]*velocity_alpha)
                self.filtered = next_point
            self.target = self.filtered
            self.pending = None
        self.hand = hand
        self.last_seen = timestamp

    def advance(self, dt, smoothing):
        if self.position is None or self.target is None:
            return self.position
        vx, vy = self.velocity
        speed = math.hypot(vx, vy)
        horizon = .025 + .045 * min(1.0, speed / 1000)
        lead_x, lead_y = vx*horizon, vy*horizon
        lead = math.hypot(lead_x, lead_y)
        if lead > 42:
            lead_x *= 42 / lead
            lead_y *= 42 / lead
        goal_x, goal_y = self.target[0] + lead_x, self.target[1] + lead_y
        dx = goal_x - self.position[0]
        dy = goal_y - self.position[1]
        distance = math.hypot(dx, dy)
        if distance <= 3.5:
            decay = math.exp(-max(0, dt) / .09)
            self.velocity = (vx*decay, vy*decay)
            return self.position
        # Predict only a few frames ahead; faster deliberate moves get less lag.
        tau = (.055 + .12 * max(0, min(.9, smoothing))) / (1 + speed/650)
        step = min(distance * (1-math.exp(-max(0, dt)/tau)), 1800 * max(0, dt))
        self.position = (self.position[0] + dx*step/distance, self.position[1] + dy*step/distance)
        decay = math.exp(-max(0, dt) / .11)
        self.velocity = (vx*decay, vy*decay)
        return self.position
