import cv2
import numpy as np
from core.events import Hand


class FlowBridge:
    """Briefly follow landmarks through missed detections using optical flow."""
    def __init__(self, timeout=.45):
        self.timeout = timeout
        self.gray = None
        self.hands = ()
        self.detected_at = -100

    def update(self, image, detections, now):
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        hands = tuple(detections)
        if hands:
            self.detected_at = now
        elif self.gray is not None and self.hands and now-self.detected_at < self.timeout:
            h,w = gray.shape
            result = []
            for hand in self.hands:
                src = np.array([[(x*w,y*h)] for x,y,_ in hand.points], dtype=np.float32)
                dst, status, _ = cv2.calcOpticalFlowPyrLK(self.gray, gray, src, None,
                    winSize=(21,21), maxLevel=3)
                if dst is None:
                    continue
                back, reverse, _ = cv2.calcOpticalFlowPyrLK(gray, self.gray, dst, None,
                    winSize=(21,21), maxLevel=3)
                if back is None:
                    continue
                good = (status.ravel() > 0) & (reverse.ravel() > 0) & (np.linalg.norm(src-back, axis=2).ravel() < 2.5)
                if good.sum() < 12:
                    continue
                matrix, inliers = cv2.estimateAffinePartial2D(src[good], dst[good], method=cv2.RANSAC,
                                                            ransacReprojThreshold=3)
                if matrix is None or inliers is None or inliers.sum() < 9:
                    continue
                transformed = cv2.transform(src, matrix).reshape(-1,2)
                if np.max(np.linalg.norm(transformed-src.reshape(-1,2),axis=1)) > max(w,h)*.18:
                    continue
                if np.any(transformed[:,0] < 0) or np.any(transformed[:,0] >= w) or np.any(transformed[:,1] < 0) or np.any(transformed[:,1] >= h):
                    continue
                points = tuple((float(x/w),float(y/h),hand.points[i][2]) for i,(x,y) in enumerate(transformed))
                result.append(Hand(hand.identity, points, hand.confidence*.95))
            hands = tuple(result)
        self.gray, self.hands = gray, hands
        return hands
