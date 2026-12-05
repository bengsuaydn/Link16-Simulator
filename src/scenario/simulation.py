import math

from src.analysis.message_log import MessageLog
from src.network.messages import Message, make_ppli, make_track_message
from src.network.npg import PPLI, SURVEILLANCE
from src.network.tdma import TdmaScheduler
from src.scenario.scenario import Scenario
from src.scenario.terminal import Terminal


class Simulation:
    def __init__(self, scenario_path: str) -> None:
        self.scenario_path = scenario_path
        self.speed = 1.0
        self.scheduler = TdmaScheduler()
        self.log = MessageLog()
        self.reset()

    def reset(self) -> None:
        self.scenario = Scenario.load(self.scenario_path)
        self.scheduler.assign_slots(self.scenario.terminals)
        self.log.clear()
        self.time = 0.0
        self.next_slot = 0
        self.running = False

    def start(self) -> None:
        self.running = True

    def pause(self) -> None:
        self.running = False

    def step(self, seconds: float) -> None:
        """Gerçek zamanda geçen süre kadar (hız çarpanıyla) ilerler."""
        if not self.running:
            return
        elapsed = seconds * self.speed
        self.time += elapsed

        for item in self.scenario.terminals + self.scenario.targets:
            item.move(elapsed)

        while self.next_slot * self.scheduler.slot_duration < self.time:
            sender = self.scheduler.current_sender(self.next_slot)
            if sender is not None:
                self._transmit(sender, self.next_slot * self.scheduler.slot_duration)
            self.next_slot += 1

        for terminal in self.scenario.terminals:
            terminal.tracks = {name: track for name, track in terminal.tracks.items()
                               if not track.is_expired(self.time)}

    def _transmit(self, sender: Terminal, now: float) -> None:
        if PPLI.can_send(sender.type):
            self._deliver(make_ppli(sender, now))

        detected = sender.detect(self.scenario.targets, now)
        if SURVEILLANCE.can_send(sender.type):
            for track in detected:
                self._deliver(make_track_message(sender, track, now))

    def _deliver(self, message: Message) -> None:
        sender = message.sender
        for terminal in self.scenario.terminals:
            if (terminal is not sender
                    and message.npg.can_receive(terminal.type)
                    and math.dist(sender.position, terminal.position) <= sender.comm_range):
                message.receivers.append(terminal)
                if message.track is not None:
                    terminal.tracks[message.track.target_name] = message.track
        self.log.add(message)