from collections import deque
from statistics import median
from vision.hand_position import palm_position
from vision.control_space import screen_point


class ControlMapper:
    """Calibrate a comfortable neutral palm position, shared by every surface."""
    def __init__(self):
        self.center = (.5, .46)
        self.radius = (.24, .20)
        self.samples = deque()
        self.collecting = False
        self.ready = False

    def begin(self):
        self.samples.clear()
        self.collecting = True
        self.ready = False

    def observe(self, frame):
        if not self.collecting:
            return
        if not frame.hands:
            self.samples.clear()
            return
        point = palm_position(frame.hands[0])
        if self.samples and frame.timestamp-self.samples[-1][0] > .2:
            self.samples.clear()
        self.samples.append((frame.timestamp, point))
        if len(self.samples) >= 5 and frame.timestamp-self.samples[0][0] >= .7:
            self.center = tuple(max(.25, min(.75, median(p[i] for _,p in self.samples))) for i in (0,1))
            self.collecting = False
            self.ready = True
            self.samples.clear()

    def map(self, x, y):
        if not self.ready:
            return screen_point(x,y)
        return tuple(max(0., min(1., .5 + (v-c)/(2*r)))
                     for v,c,r in zip((x,y), self.center, self.radius))
