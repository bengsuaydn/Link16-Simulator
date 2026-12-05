from src.scenario.movement import move_along_route


def test_moves_toward_waypoint():
    position = move_along_route((0.0, 0.0), [(10.0, 0.0)], 3600, 4)
    assert position == (4.0, 0.0)
