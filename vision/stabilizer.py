from math import hypot

from core.events import Hand


def palm(hand):
    return tuple(sum(hand.points[i][axis] for i in (0, 5, 9, 13, 17))/5 for axis in (0, 1))


class HandStabilizer:
    """Keep identities across handedness flips and bridge short detection gaps."""
    def __init__(self, hold=.35):
        self.hold = hold
        self.tracks = {}
        self.next_id = 0

    def update(self, detections, now):
        self.tracks = {key: value for key, value in self.tracks.items() if now-value[1] < .7}
        candidates = sorted((hypot(palm(hand)[0]-palm(old)[0], palm(hand)[1]-palm(old)[1]), key, i)
                            for key, (old, _) in self.tracks.items()
                            for i, hand in enumerate(detections))
        assigned, used = {}, set()
        for dist, key, i in candidates:
            if dist < .35 and key not in used and i not in assigned:
                assigned[i] = key
                used.add(key)
        output = []
        for i, hand in enumerate(detections):
            key = assigned.get(i)
            if key is None:
                key = f"hand-{self.next_id}"
                self.next_id += 1
            stable = Hand(key, hand.points, hand.confidence)
            self.tracks[key] = (stable, now)
            output.append(stable)
        for key, (hand, seen) in self.tracks.items():
            if key not in {h.identity for h in output} and now-seen <= self.hold:
                output.append(hand)
        return tuple(sorted(output, key=lambda h: h.identity))
