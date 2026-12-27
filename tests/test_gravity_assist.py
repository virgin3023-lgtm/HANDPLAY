from games.gravity import Gravity


def test_relaxed_pickup_and_delivery():
    game = Gravity()
    game.relaxed = True
    game.cursor.observe((150, 150), "test", 1)
    for _ in range(10):
        game.update(.03)
    assert game.held == 0
    game.cursor.observe((900, 380), "test", 2)
    game.cursor.observe((900, 380), "test", 2.03)
    for _ in range(30):
        game.update(.03)
    assert game.held is None
    assert game.grab_cooldown > 0
