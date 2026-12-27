from core.demo import DemoPilot
from games.fruit import Fruit
from games.gravity import Gravity
from vision.calibration import ControlMapper


def test_presentation_runs_without_camera():
    for game in (Fruit(), Gravity()):
        game.relaxed = True
        pilot = DemoPilot()
        mapper = ControlMapper()
        for i in range(100):
            game.frame(pilot.frame(game, mapper, i/30, 1/30))
            game.update(1/30)
        assert game.elapsed > 0 and game.pointer is not None
