from games.fruit import Fruit
from games.gravity import Gravity


def test_fruit_campaign_finishes_after_all_goals():
    game = Fruit()
    for level in range(1, 13):
        assert game.level == level
        goal = game.goal
        for _ in range(goal):
            game.collect()
    assert game.over


def test_gravity_campaign_has_moving_barriers():
    game = Gravity()
    game.level = 10
    game.load_level()
    walls = game.walls.copy()
    game.update(.05)
    assert len(game.walls) == len(walls)+1
    assert game.total_levels == 15
