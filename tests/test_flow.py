import cv2
import numpy as np
from core.events import Hand
from vision.flow import FlowBridge
from tools.make_replay import make_hand


def test_flow_tracks_short_gap_and_expires():
    rng = np.random.default_rng(42)
    image = rng.integers(0, 256, (240, 320, 3), dtype=np.uint8)
    moved = cv2.warpAffine(image, np.float32([[1,0,4],[0,1,2]]), (320,240))
    hand = Hand("a", tuple(map(tuple, make_hand(.5,.5))), 1)
    flow = FlowBridge()
    flow.update(image, [hand], 1)
    result = flow.update(moved, [], 1.03)
    assert len(result) == 1
    assert abs(result[0].points[0][0] - hand.points[0][0] - 4/320) < .01
    assert not flow.update(moved, [], 1.6)
