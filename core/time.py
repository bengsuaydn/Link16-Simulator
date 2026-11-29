class SimulationTime:
    def __init__(self):
        self.current_slot = 0

    def advance(self, slots=1):
        self.current_slot += slots

    def reset(self):
        self.current_slot = 0

    def get_time_ms(self, slot_duration_ms=7.8125):
        return self.current_slot * slot_duration_ms