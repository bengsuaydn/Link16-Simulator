class TDMAManager:
    def __init__(self, slot_duration_ms=7.8125):
        self.slot_duration_ms = slot_duration_ms
        self.slot_usage = {}

    def register_slot(self, net, slot, unit_name, duration_slots=1):
        """Reserve a consecutive range of slots for one transmission."""
        for occupied_slot in range(slot, slot + duration_slots):
            key = (net, occupied_slot)

            if key not in self.slot_usage:
                self.slot_usage[key] = []

            self.slot_usage[key].append(unit_name)

    def check_collisions(self):
        collisions = []

        for key, units in self.slot_usage.items():
            if len(units) > 1:
                collisions.append({
                    "net": key[0],
                    "slot": key[1],
                    "units": units
                })

        return collisions

    def reset(self):
        self.slot_usage.clear()
