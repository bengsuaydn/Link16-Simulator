from src.scenario.simulation import Simulation


def test_messages_are_logged_when_running():
    simulation = Simulation("scenarios/preset/basic.json")
    simulation.start()

    simulation.step(12.0)

    assert simulation.log.messages


def test_nothing_happens_before_start():
    simulation = Simulation("scenarios/preset/basic.json")

    simulation.step(12.0)

    assert simulation.time == 0.0
    assert simulation.log.messages == []