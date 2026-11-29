import json
from pathlib import Path

from core.time import SimulationTime
from network.tdma import TDMAManager
from network.npg import NPGManager


class Link16SimulationEngine:
    def __init__(self):
        schema_path = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "link16-schema.json"
        )

        with open(schema_path, "r", encoding="utf-8") as file:
            self.schema = json.load(file)

        self.simulation_time = SimulationTime()

        slot_duration = self.schema["tdma_structure"]["time_slot"]["duration_ms"]

        self.tdma = TDMAManager(slot_duration_ms=slot_duration)
        self.npg_manager = NPGManager(
            self.schema["network_participation_groups"]
        )
        self.message_definitions = {
            message["id"]: message
            for message in self.schema["messages"]
        }

        self.units = []
        self.messages = []
        self.results = []
        self.results_by_npg = {}

    def add_unit(self, unit):
        if any(existing.name == unit.name for existing in self.units):
            raise ValueError(f"Unit already exists: {unit.name}")

        total_slots = self.schema["tdma_structure"]["epoch"]["total_slots"]
        known_npgs = {item["npg"] for item in self.schema["network_participation_groups"]}
        if any(npg not in known_npgs for npg in unit.listening_npgs):
            raise ValueError(f"Unknown listening NPG configured for {unit.name}.")
        for assignment in unit.slot_assignments:
            if assignment.net != unit.net:
                raise ValueError(
                    f"Slot assignment NET {assignment.net} does not match "
                    f"{unit.name}'s NET {unit.net}."
                )
            if (
                not isinstance(assignment.start_slot, int)
                or not isinstance(assignment.duration_slots, int)
                or assignment.start_slot < 0
                or assignment.duration_slots < 1
                or assignment.start_slot + assignment.duration_slots > total_slots
            ):
                raise ValueError(
                    f"Invalid slot assignment for {unit.name}: start slot is "
                    f"{assignment.start_slot}, duration is {assignment.duration_slots}; "
                    f"the assignment must fit within slots 0-{total_slots - 1}."
                )

        self.units.append(unit)

    def validate_message(self, message):
        # Gönderen birim simülatöre eklenmiş mi?
        unit = next(
            (unit for unit in self.units if unit.name == message.sender),
            None
        )

        if unit is None:
            raise ValueError(f"Unknown sender: {message.sender}")

        if not unit.active:
            raise ValueError(f"Unit is inactive: {unit.name}")

        if message.net != unit.net:
            raise ValueError(
                f"NET mismatch: {unit.name} belongs to NET {unit.net}, "
                f"but the message uses NET {message.net}."
            )

        message_definition = self.message_definitions.get(message.label)
        if message_definition is None:
            raise ValueError(f"Unknown message type: {message.label}")

        allowed_npgs = message_definition.get("npgs", [])
        if message.npg not in allowed_npgs:
            raise ValueError(
                f"{message.label} cannot be used with NPG {message.npg}. "
                f"Allowed NPGs: {allowed_npgs}"
            )

        total_slots = self.schema["tdma_structure"]["epoch"]["total_slots"]
        if not isinstance(message.slot, int) or not 0 <= message.slot < total_slots:
            raise ValueError(
                f"Message slot {message.slot} is outside the epoch. "
                f"Use a slot from 0 to {total_slots - 1}."
            )

        if not isinstance(message.duration_slots, int) or message.duration_slots < 1:
            raise ValueError(
                f"Message duration must be at least 1 slot; got {message.duration_slots}."
            )

        message_last_slot = message.slot + message.duration_slots - 1
        if message_last_slot >= total_slots:
            raise ValueError(
                f"Message runs through slot {message_last_slot}, past the last "
                f"epoch slot {total_slots - 1}. Reduce its duration or move it earlier."
            )

        matching_assignments = [
            assignment
            for assignment in unit.slot_assignments
            if assignment.net == message.net and assignment.npg == message.npg
        ]
        covering_assignment = next(
            (
                assignment for assignment in matching_assignments
                if assignment.start_slot <= message.slot
                and message_last_slot
                < assignment.start_slot + assignment.duration_slots
            ),
            None,
        )
        if covering_assignment is None:
            if not unit.slot_assignments:
                raise ValueError(
                    f"{unit.name} has no slot assignments. Add a slot assignment "
                    "for this terminal before scheduling a message."
                )

            actual_range = f"{message.slot}-{message_last_slot}"
            if not matching_assignments:
                reason = f"No assignment exists for NET {message.net} / NPG {message.npg}."
            else:
                available_ranges = ", ".join(
                    f"{assignment.start_slot}-"
                    f"{assignment.start_slot + assignment.duration_slots - 1}"
                    for assignment in matching_assignments
                )
                reason = (
                    f"Message needs slots {actual_range}, but this NET/NPG is "
                    f"assigned slots {available_ranges}."
                )

            configured = "; ".join(
                f"NET {assignment.net}/NPG {assignment.npg}, slots "
                f"{assignment.start_slot}-"
                f"{assignment.start_slot + assignment.duration_slots - 1}"
                for assignment in unit.slot_assignments
            )
            raise ValueError(
                f"Slot assignment mismatch for {unit.name}: {reason} "
                f"Message requires NET {message.net}/NPG {message.npg}, "
                f"slots {actual_range}. Configured assignments: {configured}."
            )

        return True

    def schedule_message(self, message):
        self.validate_message(message)
        self.messages.append(message)

    def run(self):
        self.results.clear()
        self.results_by_npg.clear()
        self.tdma.reset()
        self.simulation_time.reset()

        for message in self.messages:
            self.tdma.register_slot(
                message.net,
                message.slot,
                message.sender,
                message.duration_slots,
            )

        collisions = self.tdma.check_collisions()

        collision_slots = {
            (collision["net"], collision["slot"])
            for collision in collisions
        }

        for message in self.messages:
            occupied_slots = range(
                message.slot,
                message.slot + message.duration_slots,
            )
            has_collision = any(
                (message.net, occupied_slot) in collision_slots
                for occupied_slot in occupied_slots
            )

            result = {
                "sender": message.sender,
                "receivers": [
                    unit.name
                    for unit in self.units
                    if unit.active
                    and unit.name != message.sender
                    and unit.net == message.net
                    and message.npg in unit.listening_npgs
                ],
                "message": message.label,
                "npg": message.npg,
                "net": message.net,
                "slot": message.slot,
                "duration_slots": message.duration_slots,
                "time_ms": (
                    self.simulation_time.get_time_ms(
                        self.tdma.slot_duration_ms
                    )
                    + message.slot * self.tdma.slot_duration_ms
                ),
                "status": (
                    "COLLISION"
                    if has_collision
                    else "TRANSMITTED"
                )
            }

            self.results.append(result)

            npg_number = message.npg

            if npg_number not in self.results_by_npg:
                self.results_by_npg[npg_number] = []

            self.results_by_npg[npg_number].append(result)

        if self.messages:
            final_slot = max(
                message.slot + message.duration_slots - 1
                for message in self.messages
            )
            self.simulation_time.advance(final_slot + 1)

        self.show_results()

    def show_results(self):
        print("\n===== LINK 16 SIMULATION =====")

        for result in self.results:
            print(
                f'{result["sender"]} | '
                f'{result["message"]} | '
                f'NET: {result["net"]} | '
                f'SLOT: {result["slot"]} | '
                f'{result["status"]}'
            )

        print(f"\nTotal messages: {len(self.messages)}")
        print(f"Collisions: {len(self.tdma.check_collisions())}")
        print("============================")
