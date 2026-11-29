from core.engine import Link16SimulationEngine
from models.unit import Unit
from models.message import Message
from models.slot_assignment import SlotAssignment


def main():
    simulator = Link16SimulationEngine()

    # Units
    aircraft1 = Unit("Aircraft-1", "Aircraft", "JTIDS", 1, slot_assignments=[SlotAssignment(1, 1, 100)])
    aircraft2 = Unit("Aircraft-2", "Aircraft", "JTIDS", 1, slot_assignments=[SlotAssignment(1, 1, 100)])
    ground1 = Unit("Ground-1", "Ground", "JTIDS", 1, slot_assignments=[SlotAssignment(1, 1, 101)])

    simulator.add_unit(aircraft1)
    simulator.add_unit(aircraft2)
    simulator.add_unit(ground1)

    # Messages
    simulator.schedule_message(
        Message("J0.0", "Aircraft-1", 1, 1, 100)
    )

    simulator.schedule_message(
        Message("J0.0", "Aircraft-2", 1, 1, 100)
    )

    simulator.schedule_message(
        Message("J0.0", "Ground-1", 1, 1, 101)
    )

    # Run simulation
    simulator.run()


if __name__ == "__main__":
    main()
