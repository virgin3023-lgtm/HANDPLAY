import threading
import time

import cv2
import mediapipe as mp
from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage

from core.events import Frame, Hand
from core.paths import resource
from vision.stabilizer import HandStabilizer
from vision.landmarks import draw_hand
from vision.flow import FlowBridge


class CameraWorker(QThread):
    frame_ready = Signal(object, object)
    status = Signal(str)

    def __init__(self, settings, parent=None):
        super().__init__(parent)
        self.settings = settings.copy()
        self.stop_event = threading.Event()

    def stop(self):
        self.stop_event.set()

    def run(self):
        cap = None
        try:
            self.status.emit("Подключение")
            cap = cv2.VideoCapture(int(self.settings["camera"]), cv2.CAP_DSHOW)
            if not cap.isOpened():
                cap.release()
                cap = cv2.VideoCapture(int(self.settings["camera"]))
            if not cap.isOpened():
                raise RuntimeError("Камера недоступна. Проверьте подключение и разрешения Windows.")
            width, height = map(int, self.settings["resolution"].split("x"))
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            options = mp.tasks.vision.HandLandmarkerOptions(
                base_options=mp.tasks.BaseOptions(model_asset_path=str(resource("assets/models/hand_landmarker.task"))),
                running_mode=mp.tasks.vision.RunningMode.VIDEO, num_hands=1 if self.settings.get("low_power", False) else 2,
                min_hand_detection_confidence=0.40, min_hand_presence_confidence=0.38,
                min_tracking_confidence=0.40)
            with mp.tasks.vision.HandLandmarker.create_from_options(options) as detector:
                self.status.emit("Камера активна")
                last_ms = -1
                failures = 0
                stabilizer = HandStabilizer()
                flow = FlowBridge()
                while not self.stop_event.is_set():
                    ok, image = cap.read()
                    if not ok:
                        failures += 1
                        if failures > 15:
                            raise RuntimeError("Не удалось получить кадр с камеры.")
                        self.stop_event.wait(0.03)
                        continue
                    failures = 0
                    # Process and preview only the pixels needed for hand tracking.
                    limit = 640 if self.settings.get("low_power", False) else 800
                    scale = min(1.0, limit / max(image.shape[:2]))
                    if scale < 1:
                        image = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
                    if self.settings["mirror"]:
                        image = cv2.flip(image, 1)
                    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                    now = time.monotonic()
                    ms = max(last_ms + 1, int(now * 1000))
                    last_ms = ms
                    # Keep inference latency low even with a high-resolution camera.
                    inference = rgb
                    result = detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=inference), ms)
                    hands = []
                    for points, handed in zip(result.hand_landmarks, result.handedness):
                        category = handed[0]
                        identity = category.category_name
                        coords = tuple((p.x, p.y, p.z) for p in points)
                        hands.append(Hand(identity, coords, float(category.score)))
                    hands = flow.update(inference, hands, now)
                    hands = stabilizer.update(hands, now)
                    if self.settings["landmarks"]:
                        for hand in hands:
                            draw_hand(rgb, hand.points)
                    h, w, _ = rgb.shape
                    preview = QImage(rgb.data, w, h, rgb.strides[0], QImage.Format.Format_RGB888).copy()
                    self.frame_ready.emit(Frame(now, tuple(hands)), preview)
        except Exception as exc:
            self.status.emit(str(exc))
        finally:
            if cap is not None:
                cap.release()
