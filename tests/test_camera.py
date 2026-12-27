from vision.camera import CameraWorker
import vision.camera as camera
from core.storage import DEFAULTS


def test_missing_camera_releases_capture(monkeypatch):
    captures = []
    class Missing:
        def __init__(self, *args):
            self.released = False
            captures.append(self)
        def isOpened(self):
            return False
        def release(self):
            self.released = True
    monkeypatch.setattr(camera.cv2, "VideoCapture", Missing)
    worker = CameraWorker(DEFAULTS)
    statuses = []
    worker.status.connect(statuses.append)
    worker.run()
    assert all(c.released for c in captures)
    assert any("недоступна" in s for s in statuses)
