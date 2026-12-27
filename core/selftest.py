import json
import os
import tempfile
import traceback
from pathlib import Path


def run(report_path):
    results = {}
    try:
        import numpy as np
        import mediapipe as mp
        import pygame as pg
        from core.paths import resource
        from core.storage import Store
        from core.session import GAMES
        from core.events import Frame
        from vision.gestures import GestureEngine
        from games.base import W, H

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(resource("assets/models/hand_landmarker.task"))),
            running_mode=mp.tasks.vision.RunningMode.VIDEO, num_hands=2)
        with mp.tasks.vision.HandLandmarker.create_from_options(options) as detector:
            detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,
                data=np.zeros((240, 320, 3), dtype=np.uint8)), 1)
        results["mediapipe_model"] = True
        pg.font.init()
        surface = pg.Surface((W,H))
        for name, cls in GAMES.items():
            game = cls()
            game.update(.016)
            game.draw(surface)
            results[name] = True
        GestureEngine().process(Frame(1, ()))
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / "test.sqlite3")
            store.session("FRUIT SLASH", 10, 1, 2, 0)
            assert store.stats()[1]["FRUIT SLASH"] == 10
            store.close()
        results["storage"] = True
        from PySide6.QtWidgets import QApplication, QLabel
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        app = QApplication.instance() or QApplication([])
        widget = QLabel("HANDPLAY")
        widget.show()
        app.processEvents()
        assert not widget.grab().isNull()
        widget.close()
        results["qt"] = True
    except Exception:
        results["error"] = traceback.format_exc()
    Path(report_path).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 1 if "error" in results else 0
