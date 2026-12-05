from src.scenario.target import Target, TargetIdentity, TargetType


def test_new_target_has_no_route():
    t = Target("H-1", TargetIdentity.HOSTILE, TargetType.AIR, (0.0, 0.0))
    assert t.route == []