"""Expanded Link 16 simulator GUI backed by the project's JSON schema."""

import json
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QFrame,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.engine import Link16SimulationEngine
from models.message import Message
from models.slot_assignment import SlotAssignment
from models.unit import Unit


COLORS = {
    "background": "#0b1220",
    "panel": "#111c2e",
    "panel_alt": "#16243a",
    "border": "#263852",
    "text": "#e6edf7",
    "muted": "#91a4bd",
    "accent": "#39c6b4",
    "blue": "#69a9ff",
    "red": "#ff6b75",
    "green": "#5bd69a",
}


def make_table(headers):
    table = QTableWidget(0, len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setAlternatingRowColors(True)
    table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    table.horizontalHeader().setStretchLastSection(True)
    table.verticalHeader().setVisible(False)
    return table


def put_row(table, values):
    row = table.rowCount()
    table.insertRow(row)
    for column, value in enumerate(values):
        item = QTableWidgetItem(str(value))
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        table.setItem(row, column, item)
    return row


def pretty(value):
    return json.dumps(value, ensure_ascii=False, indent=2)


class Link16Workbench(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("LINK 16  /  SIMULATION WORKBENCH")
        self.resize(1280, 820)
        self.setMinimumSize(900, 620)
        self.schema = json.loads((PROJECT_ROOT / "data" / "link16-schema.json").read_text(encoding="utf-8"))
        self.units = []
        self.messages = []
        self.last_engine = None
        self.message_definitions = self.schema.get("messages", [])
        self.npg_definitions = self.schema.get("network_participation_groups", [])
        self.terminal_definitions = self.schema.get("terminal_types", [])
        self._build_ui()
        self._refresh_all()
        self._update_npg_choices()

    def _build_ui(self):
        self.setStyleSheet(f"""
            QWidget {{ background: {COLORS['background']}; color: {COLORS['text']}; font-family: 'Avenir Next', 'Segoe UI', sans-serif; font-size: 13px; }}
            QFrame#Panel {{ background: {COLORS['panel']}; border: 1px solid {COLORS['border']}; border-radius: 12px; }}
            QLabel#Muted {{ color: {COLORS['muted']}; }}
            QLabel#Title {{ font-size: 25px; font-weight: 700; letter-spacing: 1px; }}
            QLabel#Section {{ color: {COLORS['accent']}; font-size: 11px; font-weight: 700; letter-spacing: 1.4px; }}
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {{ background: {COLORS['panel_alt']}; border: 1px solid {COLORS['border']}; border-radius: 6px; padding: 7px; min-height: 22px; }}
            QComboBox QAbstractItemView {{ background: {COLORS['panel_alt']}; selection-background-color: #25466a; }}
            QPushButton {{ background: {COLORS['panel_alt']}; border: 1px solid {COLORS['border']}; border-radius: 7px; padding: 9px 14px; font-weight: 600; }}
            QPushButton:hover {{ border-color: {COLORS['accent']}; }}
            QPushButton#Primary {{ background: #087f78; border-color: #12a99e; color: white; }}
            QTabWidget::pane {{ border: 1px solid {COLORS['border']}; border-radius: 9px; top: -1px; }}
            QTabBar::tab {{ background: {COLORS['panel']}; color: {COLORS['muted']}; padding: 11px 18px; border: 1px solid {COLORS['border']}; border-top-left-radius: 7px; border-top-right-radius: 7px; margin-right: 3px; }}
            QTabBar::tab:selected {{ color: {COLORS['text']}; background: {COLORS['panel_alt']}; border-bottom-color: {COLORS['accent']}; }}
            QTableWidget {{ background: {COLORS['panel']}; alternate-background-color: {COLORS['panel_alt']}; gridline-color: {COLORS['border']}; border: 1px solid {COLORS['border']}; border-radius: 8px; }}
            QHeaderView::section {{ background: {COLORS['panel_alt']}; color: {COLORS['muted']}; padding: 8px; border: 0; border-bottom: 1px solid {COLORS['border']}; font-weight: 700; }}
            QTextBrowser {{ background: {COLORS['panel']}; border: 1px solid {COLORS['border']}; border-radius: 8px; padding: 8px; }}
            QCheckBox {{ spacing: 8px; }}
        """)

        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(14)

        header = QHBoxLayout()
        brand = QVBoxLayout()
        kicker = QLabel("TACTICAL DATA LINK  /  PROTOTYPE")
        kicker.setObjectName("Section")
        title = QLabel("LINK 16 SIMULATION WORKBENCH")
        title.setObjectName("Title")
        subtitle = QLabel("Senaryo oluştur · mesajları zamanla · ağ şemasını incele")
        subtitle.setObjectName("Muted")
        brand.addWidget(kicker)
        brand.addWidget(title)
        brand.addWidget(subtitle)
        header.addLayout(brand)
        header.addStretch()
        self.status_badge = QLabel("●  READY")
        self.status_badge.setStyleSheet(f"color: {COLORS['green']}; font-weight: 700; padding: 9px 13px; background: {COLORS['panel']}; border: 1px solid {COLORS['border']}; border-radius: 12px;")
        header.addWidget(self.status_badge, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(header)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._dashboard_tab(), "OVERVIEW")
        self.tabs.addTab(self._scenario_tab(), "SCENARIO & RUN")
        self.tabs.addTab(self._catalog_tab(), "MESSAGE / NPG CATALOG")
        self.tabs.addTab(self._reference_tab(), "LINK 16 REFERENCE")
        layout.addWidget(self.tabs)
        self.setCentralWidget(root)

    def _panel(self, title, note=None):
        frame = QFrame()
        frame.setObjectName("Panel")
        box = QVBoxLayout(frame)
        box.setContentsMargins(15, 13, 15, 15)
        box.setSpacing(10)
        label = QLabel(title.upper())
        label.setObjectName("Section")
        box.addWidget(label)
        if note:
            sub = QLabel(note)
            sub.setObjectName("Muted")
            sub.setWordWrap(True)
            box.addWidget(sub)
        return frame, box

    def _metric(self, caption, value="0"):
        frame, box = self._panel(caption)
        label = QLabel(value)
        label.setStyleSheet("font-size: 27px; font-weight: 700;")
        box.addWidget(label)
        return frame, label

    def _dashboard_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        metric_row = QGridLayout()
        self.metric_units_panel, self.metric_units = self._metric("Participants")
        self.metric_messages_panel, self.metric_messages = self._metric("Scheduled messages")
        self.metric_npg_panel, self.metric_npg = self._metric("NPG definitions", str(len(self.npg_definitions)))
        self.metric_types_panel, self.metric_types = self._metric("Message types", str(len(self.message_definitions)))
        for col, panel in enumerate([self.metric_units_panel, self.metric_messages_panel, self.metric_npg_panel, self.metric_types_panel]):
            metric_row.addWidget(panel, 0, col)
        layout.addLayout(metric_row)

        split = QHBoxLayout()
        panel, box = self._panel("Scenario participants", "Simülatöre eklenmiş birimler ve seçili terminal türleri")
        self.dashboard_units = make_table(["Unit", "Platform", "Terminal", "NET", "Listening NPGs", "Slot assignments", "State"])
        box.addWidget(self.dashboard_units)
        split.addWidget(panel, 3)
        panel, box = self._panel("Latest simulation", "Son çalıştırmanın iletim durumları")
        self.dashboard_results = make_table(["Sender", "Eligible receivers", "Message", "NET", "Slot", "Status"])
        box.addWidget(self.dashboard_results)
        split.addWidget(panel, 4)
        layout.addLayout(split)

        panel, box = self._panel("Model scope", "Arayüz, mevcut motorun gerçekten yaptığı işlemleri ve şemada bulunan referans verilerini birlikte gösterir.")
        scope = QLabel("Aktif simülasyon: mesaj doğrulama, NET/slot çakışma kontrolü, slot zamanını hesaplama.\nŞema referansı: fiziksel katman, TDMA, Link Layer, NPG, mesaj kataloğu ve terminal sınıfları.\nFrekans atlama, şifreleme, RF yayılımı, payload kodlama ve gerçek ağ senkronizasyonu motor tarafından modellenmiyor.")
        scope.setWordWrap(True)
        scope.setStyleSheet(f"color: {COLORS['muted']}; line-height: 1.5;")
        box.addWidget(scope)
        layout.addWidget(panel)
        return page

    def _scenario_tab(self):
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(14, 14, 14, 14)
        top = QHBoxLayout()

        panel, box = self._panel("Add participant")
        form = QFormLayout()
        self.unit_name = QLineEdit()
        self.platform = QComboBox()
        self.platform.addItems(["Aircraft", "Ground", "Ship", "UAV", "Other"])
        self.terminal = QComboBox()
        self.terminal.addItems([item["name"] for item in self.terminal_definitions])
        self.net = QSpinBox()
        self.net.setRange(0, 127)
        self.net.setValue(1)
        self.active = QCheckBox("Active participant")
        self.active.setChecked(True)
        self.listening_npgs = QListWidget()
        self.listening_npgs.setMaximumHeight(100)
        for definition in self.npg_definitions:
            item = QListWidgetItem(
                f'{definition.get("npg")} — {definition.get("name", "")} '
                f'({definition.get("function", "")})'
            )
            item.setData(Qt.ItemDataRole.UserRole, definition.get("npg"))
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            self.listening_npgs.addItem(item)
        form.addRow("Name", self.unit_name)
        form.addRow("Platform", self.platform)
        form.addRow("Terminal class", self.terminal)
        form.addRow("NET", self.net)
        form.addRow("Listening NPGs", self.listening_npgs)
        form.addRow("Status", self.active)
        box.addLayout(form)
        add_unit = QPushButton("＋  Add participant")
        add_unit.clicked.connect(self._add_unit)
        box.addWidget(add_unit)
        top.addWidget(panel, 1)

        panel, box = self._panel("Schedule message", "Mesaj/NPG seçenekleri JSON şemasındaki izinlere göre daraltılır.")
        form = QFormLayout()
        self.sender = QComboBox()
        self.message_type = QComboBox()
        self.message_type.addItems([m["id"] for m in self.message_definitions])
        self.message_type.currentTextChanged.connect(self._update_npg_choices)
        self.npg = QComboBox()
        self.message_net = QSpinBox()
        self.message_net.setRange(0, 127)
        self.message_net.setValue(1)
        self.slot = QSpinBox()
        self.slot.setRange(0, 98303)
        self.duration_slots = QSpinBox()
        self.duration_slots.setRange(1, 98304)
        self.duration_slots.setValue(1)
        form.addRow("Sender", self.sender)
        form.addRow("Message", self.message_type)
        form.addRow("Allowed NPG", self.npg)
        form.addRow("NET", self.message_net)
        form.addRow("Time slot", self.slot)
        form.addRow("Duration (slots)", self.duration_slots)
        box.addLayout(form)
        add_message = QPushButton("＋  Schedule message")
        add_message.clicked.connect(self._add_message)
        box.addWidget(add_message)
        top.addWidget(panel, 1)
        layout.addLayout(top)

        panel, box = self._panel(
            "Terminal slot assignments",
            "Terminalin kullanabileceği NET, NPG ve slot aralığını burada tanımla.",
        )
        assignment_form = QFormLayout()
        self.assignment_unit = QComboBox()
        self.assignment_unit.currentTextChanged.connect(self._sync_assignment_net)
        self.assignment_net = QSpinBox()
        self.assignment_net.setRange(0, 127)
        self.assignment_net.setValue(1)
        self.assignment_net.setEnabled(False)
        self.assignment_npg = QComboBox()
        self.assignment_npg.addItems([str(item.get("npg")) for item in self.npg_definitions])
        self.assignment_start_slot = QSpinBox()
        self.assignment_start_slot.setRange(0, 98303)
        self.assignment_duration = QSpinBox()
        self.assignment_duration.setRange(1, 98304)
        assignment_form.addRow("Terminal", self.assignment_unit)
        assignment_form.addRow("NET", self.assignment_net)
        assignment_form.addRow("NPG", self.assignment_npg)
        assignment_form.addRow("First slot", self.assignment_start_slot)
        assignment_form.addRow("Number of slots", self.assignment_duration)
        box.addLayout(assignment_form)
        add_assignment = QPushButton("＋  Add slot assignment")
        add_assignment.clicked.connect(self._add_slot_assignment)
        box.addWidget(add_assignment)
        self.assignment_table = make_table(["Terminal", "NET", "NPG", "First slot", "Slots"])
        self.assignment_table.setMaximumHeight(130)
        box.addWidget(self.assignment_table)
        layout.addWidget(panel)

        actions = QHBoxLayout()
        load_file = QPushButton("Load scenario JSON…")
        load_file.clicked.connect(self._load_scenario_file)
        load = QPushButton("Load default scenario")
        load.clicked.connect(self._load_scenario)
        save_file = QPushButton("Save scenario JSON…")
        save_file.clicked.connect(self._save_scenario_file)
        clear = QPushButton("Clear scenario")
        clear.clicked.connect(self._clear_scenario)
        run = QPushButton("▶  RUN SIMULATION")
        run.setObjectName("Primary")
        run.clicked.connect(self._run_simulation)
        actions.addWidget(load_file)
        actions.addWidget(load)
        actions.addWidget(save_file)
        actions.addWidget(clear)
        actions.addStretch()
        actions.addWidget(run)
        layout.addLayout(actions)

        self.scenario_tables = QTabWidget()
        panel, box = self._panel("Scheduled messages")
        self.message_table = make_table(["Sender", "Message", "NPG", "NET", "Start slot", "Duration"])
        self.message_table.setMinimumHeight(220)
        box.addWidget(self.message_table)
        self.scenario_tables.addTab(panel, "SCHEDULED MESSAGES")
        panel, box = self._panel("Simulation output")
        self.result_table = make_table(["Sender", "Eligible receivers", "Message", "NPG", "NET", "Start slot", "Duration", "Time ms", "Status"])
        self.result_table.setMinimumHeight(220)
        box.addWidget(self.result_table)
        self.scenario_tables.addTab(panel, "SIMULATION RESULTS")
        layout.addWidget(self.scenario_tables, 1)
        self.units_table = self.dashboard_units

        # Keep all controls reachable on shorter displays without compressing
        # the form and action rows into each other.
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(content)
        page = QWidget()
        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)
        return page

    def _catalog_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        tools = QHBoxLayout()
        self.catalog_search = QLineEdit()
        self.catalog_search.setPlaceholderText("Search by J-series ID, name, category or NPG…")
        self.catalog_search.textChanged.connect(self._filter_catalog)
        tools.addWidget(self.catalog_search)
        layout.addLayout(tools)
        split = QHBoxLayout()
        self.catalog_table = make_table(["ID", "Name", "Category", "Allowed NPGs", "Confidence"])
        self.catalog_table.itemSelectionChanged.connect(self._show_message_detail)
        split.addWidget(self.catalog_table, 3)
        panel, box = self._panel("Message details", "Şemadaki açıklama, alanlar, kaynak ve güven düzeyi")
        self.message_detail = QTextBrowser()
        box.addWidget(self.message_detail)
        split.addWidget(panel, 2)
        layout.addLayout(split, 1)
        npg_panel, npg_box = self._panel("Network Participation Groups", "Tanımlar JSON şemasından okunur; simülasyon motoru NPG kullanımını mesaj doğrulaması için kullanır.")
        self.npg_table = make_table(["NPG", "Name", "Purpose", "Associated messages", "Confidence"])
        npg_box.addWidget(self.npg_table)
        layout.addWidget(npg_panel, 1)
        return page

    def _reference_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        self.reference_tabs = QTabWidget()
        sections = [
            ("Physical layer", "physical_layer"),
            ("TDMA", "tdma_structure"),
            ("Link layer", "link_layer"),
            ("Simulation header", "simulation_network_header"),
            ("Terminal classes", "terminal_types"),
            ("Coverage / statistics", "statistics"),
            ("Standards / metadata", "metadata"),
        ]
        self.reference_views = {}
        for label, key in sections:
            view = QTextBrowser()
            view.setOpenExternalLinks(False)
            self.reference_views[key] = view
            self.reference_tabs.addTab(view, label)
        layout.addWidget(self.reference_tabs)
        info = QLabel("Bu sayfa JSON şemasındaki referans verilerini gösterir. Bir bilginin burada bulunması, simülasyon motorunun o özelliği modellediği anlamına gelmez.")
        info.setObjectName("Muted")
        info.setWordWrap(True)
        layout.addWidget(info)
        return page

    def _refresh_all(self):
        self.metric_units.setText(str(len(self.units)))
        self.metric_messages.setText(str(len(self.messages)))
        self.dashboard_units.setRowCount(0)
        for unit in self.units:
            put_row(self.dashboard_units, [unit.name, unit.platform_type, unit.terminal_type, unit.net, ", ".join(map(str, unit.listening_npgs)) or "—", len(unit.slot_assignments), "ACTIVE" if unit.active else "INACTIVE"])
        self.sender.clear()
        self.sender.addItems([unit.name for unit in self.units])
        self.assignment_unit.clear()
        self.assignment_unit.addItems([unit.name for unit in self.units])
        self.assignment_table.setRowCount(0)
        for unit in self.units:
            for assignment in unit.slot_assignments:
                put_row(self.assignment_table, [unit.name, assignment.net, assignment.npg, assignment.start_slot, assignment.duration_slots])
        self.message_table.setRowCount(0)
        for msg in self.messages:
            put_row(self.message_table, [msg.sender, msg.label, msg.npg, msg.net, msg.slot, msg.duration_slots])
        self._fill_catalog()
        self._fill_references()

    def _fill_catalog(self):
        self.catalog_table.setRowCount(0)
        for msg in self.message_definitions:
            put_row(self.catalog_table, [msg.get("id", ""), msg.get("name", ""), msg.get("category", ""), ", ".join(map(str, msg.get("npgs", []))) or "—", msg.get("confidence", "—")])
        self.npg_table.setRowCount(0)
        for npg in self.npg_definitions:
            put_row(self.npg_table, [npg.get("npg"), npg.get("name"), npg.get("function"), ", ".join(npg.get("associated_messages", [])) or "—", npg.get("confidence", "—")])

    def _fill_references(self):
        for key in ["physical_layer", "tdma_structure", "link_layer", "simulation_network_header", "terminal_types", "statistics"]:
            self.reference_views[key].setPlainText(pretty(self.schema.get(key, {})))
        metadata = {key: self.schema.get(key) for key in ["schema_version", "title", "description", "generated", "governing_standards", "label_categories"]}
        self.reference_views["metadata"].setPlainText(pretty(metadata))

    def _update_npg_choices(self, *_):
        if not hasattr(self, "npg"):
            return
        self.npg.clear()
        definition = next((m for m in self.message_definitions if m.get("id") == self.message_type.currentText()), None)
        if definition:
            for number in definition.get("npgs", []):
                npg_def = next((item for item in self.npg_definitions if item.get("npg") == number), {})
                self.npg.addItem(f"{number} — {npg_def.get('name', '')}", number)

    def _add_slot_assignment(self):
        name = self.assignment_unit.currentText()
        unit = next((item for item in self.units if item.name == name), None)
        if unit is None:
            QMessageBox.warning(self, "No terminal", "Add a participant before assigning slots.")
            return
        if self.assignment_net.value() != unit.net:
            QMessageBox.warning(self, "NET mismatch", "The assignment NET must match this terminal's NET.")
            return
        assignment = SlotAssignment(
            self.assignment_net.value(), int(self.assignment_npg.currentText()),
            self.assignment_start_slot.value(), self.assignment_duration.value(),
        )
        candidate = Unit(
            unit.name, unit.platform_type, unit.terminal_type, unit.net,
            unit.active, [*unit.slot_assignments, assignment],
        )
        try:
            Link16SimulationEngine().add_unit(candidate)
        except Exception as error:
            QMessageBox.warning(self, "Slot assignment", str(error))
            return
        unit.slot_assignments.append(assignment)
        self._refresh_all()

    def _sync_assignment_net(self, *_):
        name = self.assignment_unit.currentText()
        unit = next((item for item in self.units if item.name == name), None)
        if unit:
            self.assignment_net.setValue(unit.net)

    def _add_unit(self):
        name = self.unit_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing name", "Enter a participant name.")
            return
        if any(unit.name == name for unit in self.units):
            QMessageBox.warning(self, "Duplicate name", "A participant with this name already exists.")
            return
        listening_npgs = [
            self.listening_npgs.item(index).data(Qt.ItemDataRole.UserRole)
            for index in range(self.listening_npgs.count())
            if self.listening_npgs.item(index).checkState() == Qt.CheckState.Checked
        ]
        self.units.append(Unit(
            name, self.platform.currentText(), self.terminal.currentText(),
            self.net.value(), self.active.isChecked(), listening_npgs=listening_npgs,
        ))
        self.unit_name.clear()
        for index in range(self.listening_npgs.count()):
            self.listening_npgs.item(index).setCheckState(Qt.CheckState.Unchecked)
        self._refresh_all()

    def _add_message(self):
        if not self.units:
            QMessageBox.warning(self, "No participants", "Add a participant first.")
            return
        if self.npg.count() == 0:
            QMessageBox.warning(self, "No allowed NPG", "This schema message has no selectable NPG.")
            return
        sender = self.sender.currentText()
        unit = next((item for item in self.units if item.name == sender), None)
        if unit and not unit.active:
            QMessageBox.warning(self, "Inactive participant", "Activate this participant before scheduling its message.")
            return
        self.message_net.setValue(unit.net if unit else self.message_net.value())
        msg = Message(
            self.message_type.currentText(),
            sender,
            int(self.npg.currentData()),
            self.message_net.value(),
            self.slot.value(),
            duration_slots=self.duration_slots.value(),
        )
        try:
            engine = Link16SimulationEngine()
            for item in self.units:
                engine.add_unit(item)
            engine.schedule_message(msg)
        except Exception as error:
            QMessageBox.warning(self, "Message validation", str(error))
            return
        self.messages.append(msg)
        self._refresh_all()

    def _load_scenario(self):
        self._read_scenario(PROJECT_ROOT / "scenarios" / "default_scenario.json")

    def _load_scenario_file(self):
        filename, _ = QFileDialog.getOpenFileName(
            self, "Load scenario", str(PROJECT_ROOT / "scenarios"), "JSON files (*.json)"
        )
        if filename:
            self._read_scenario(Path(filename))

    def _read_scenario(self, path):
        try:
            scenario = json.loads(path.read_text(encoding="utf-8"))
            self.units = [
                Unit(
                    item["name"], item["platform_type"], item["terminal_type"],
                    item["net"], item.get("active", True),
                    [SlotAssignment(**entry) for entry in item.get("slot_assignments", [])],
                    item.get("listening_npgs", []),
                )
                for item in scenario["units"]
            ]
            self.messages = [
                Message(
                    item["label"],
                    item["sender"],
                    item["npg"],
                    item["net"],
                    item["slot"],
                    duration_slots=item.get("duration_slots", 1),
                )
                for item in scenario["messages"]
            ]
            self.last_engine = None
            self.dashboard_results.setRowCount(0)
            self.result_table.setRowCount(0)
            self._refresh_all()
            self.status_badge.setText(f"●  {scenario.get('name', 'SCENARIO LOADED').upper()}")
            self.status_badge.setStyleSheet(f"color: {COLORS['blue']}; font-weight: 700; padding: 9px 13px; background: {COLORS['panel']}; border: 1px solid {COLORS['border']}; border-radius: 12px;")
        except Exception as error:
            QMessageBox.critical(self, "Scenario error", str(error))

    def _save_scenario_file(self):
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save scenario",
            str(PROJECT_ROOT / "scenarios" / "scenario.json"),
            "JSON files (*.json)",
        )
        if not filename:
            return
        scenario = {
            "name": Path(filename).stem,
            "units": [
                {
                    "name": unit.name,
                    "platform_type": unit.platform_type,
                    "terminal_type": unit.terminal_type,
                    "net": unit.net,
                    "active": unit.active,
                    "listening_npgs": unit.listening_npgs,
                    "slot_assignments": [
                        {
                            "net": assignment.net,
                            "npg": assignment.npg,
                            "start_slot": assignment.start_slot,
                            "duration_slots": assignment.duration_slots,
                        }
                        for assignment in unit.slot_assignments
                    ],
                }
                for unit in self.units
            ],
            "messages": [
                {
                    "label": message.label,
                    "sender": message.sender,
                    "npg": message.npg,
                    "net": message.net,
                    "slot": message.slot,
                    "duration_slots": message.duration_slots,
                }
                for message in self.messages
            ],
        }
        try:
            Path(filename).write_text(
                json.dumps(scenario, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            self.status_badge.setText(f"●  SAVED  ·  {Path(filename).name}")
        except Exception as error:
            QMessageBox.critical(self, "Save scenario", str(error))

    def _clear_scenario(self):
        self.units.clear()
        self.messages.clear()
        self.last_engine = None
        self.result_table.setRowCount(0)
        self.dashboard_results.setRowCount(0)
        self._refresh_all()
        self.status_badge.setText("●  READY")

    def _run_simulation(self):
        if not self.units or not self.messages:
            QMessageBox.warning(self, "Incomplete scenario", "Add at least one participant and one message.")
            return
        try:
            engine = Link16SimulationEngine()
            for unit in self.units:
                engine.add_unit(unit)
            for message in self.messages:
                engine.schedule_message(message)
            engine.run()
            self.last_engine = engine
            self.result_table.setRowCount(0)
            self.dashboard_results.setRowCount(0)
            for result in engine.results:
                values = [result["sender"], ", ".join(result["receivers"]) or "—", result["message"], result["npg"], result["net"], result["slot"], result["duration_slots"], f'{result["time_ms"]:.4f}', result["status"]]
                row = put_row(self.result_table, values)
                put_row(self.dashboard_results, [result["sender"], ", ".join(result["receivers"]) or "—", result["message"], result["net"], result["slot"], result["status"]])
                status_item = self.result_table.item(row, 8)
                if result["status"] == "COLLISION":
                    status_item.setForeground(Qt.GlobalColor.red)
                else:
                    status_item.setForeground(Qt.GlobalColor.green)
            self.status_badge.setText(f"●  COMPLETE  ·  {len(engine.results)} MESSAGES")
            self.status_badge.setStyleSheet(f"color: {COLORS['green']}; font-weight: 700; padding: 9px 13px; background: {COLORS['panel']}; border: 1px solid {COLORS['border']}; border-radius: 12px;")
            self._refresh_all()
        except Exception as error:
            QMessageBox.critical(self, "Simulation error", str(error))

    def _filter_catalog(self, query):
        query = query.casefold().strip()
        for row in range(self.catalog_table.rowCount()):
            visible = not query or any(query in (self.catalog_table.item(row, col).text().casefold() if self.catalog_table.item(row, col) else "") for col in range(self.catalog_table.columnCount()))
            self.catalog_table.setRowHidden(row, not visible)

    def _show_message_detail(self):
        row = self.catalog_table.currentRow()
        if row < 0:
            return
        message_id = self.catalog_table.item(row, 0).text()
        definition = next((item for item in self.message_definitions if item.get("id") == message_id), {})
        self.message_detail.setPlainText(pretty(definition))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Link16Workbench()
    window.show()
    sys.exit(app.exec())
