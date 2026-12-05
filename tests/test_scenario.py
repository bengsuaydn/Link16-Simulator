from src.scenario.scenario import Scenario


def test_loads_preset_scenario():
    scenario = Scenario.load("scenarios/preset/basic.json")

    assert scenario.is_preset
    assert len(scenario.terminals) == 3
    assert len(scenario.targets) == 1