"""Generate deterministic landmark input for camera-free integration tests."""
import json
import math
from pathlib import Path


def make_hand(x, y, pinch=False):
    offsets = [(0,.07,0),(-.035,.035,0),(-.06,.01,0),(-.08,-.01,0),(-.1,-.025,0),
               (-.035,-.02,0),(-.04,-.05,0),(-.045,-.08,0),(-.05,-.12,0),
               (0,-.025,0),(0,-.065,0),(0,-.1,0),(0,-.15,0),
               (.03,-.02,0),(.04,-.06,0),(.05,-.09,0),(.06,-.13,0),
               (.055,0,0),(.075,-.03,0),(.09,-.055,0),(.105,-.085,0)]
    points = [[round(x+dx,4), round(y+dy,4), z] for dx,dy,z in offsets]
    if pinch:
        points[4] = points[8][:]
    return points


def main():
    frames = []
    for i in range(120):
        t = i / 30
        x = .5 + .31 * math.sin(t * math.pi * 1.4)
        y = .5 + .24 * math.sin(t * math.pi * .8)
        frames.append({"time": round(t, 5), "hands": [
            {"id": "Right", "confidence": .99, "points": make_hand(x,y, 45 <= i < 75)}]})
    path = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "hand_motion.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"frames": frames}, separators=(",",":")), encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
