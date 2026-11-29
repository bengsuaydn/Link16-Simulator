"""Simple Tkinter interface for creating and running a TSA Level 0 scenario."""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from config.loader import Level0Configuration, load_configuration
from core.level0_simulation import run_level0_simulation
from models.j_message import JMessage
from models.terminal import PrimaryMode, SecondaryMode, Terminal


PRIMARY_MODE_LABELS = {
    "NTR (1)": PrimaryMode.NTR,
    "JTIDS Unit Participant (2)": PrimaryMode.JTIDS_UNIT_PARTICIPANT,
}
SECONDARY_MODE_LABELS = {
    "None (0)": SecondaryMode.NONE,
    "Net Position Reference (1)": SecondaryMode.NET_POSITION_REFERENCE,
    "Primary Navigation Controller (2)": SecondaryMode.PRIMARY_NAVIGATION_CONTROLLER,
    "Secondary Navigation Controller (3)": SecondaryMode.SECONDARY_NAVIGATION_CONTROLLER,
}


class Level0App:
    def __init__(self, root: tk.Tk, configuration_path: Path | None = None) -> None:
        self.root = root
        self.terminals: list[Terminal] = []
        self.messages: list[JMessage] = []

        root.title("Link 16 Simülatörü - TSA Level 0")
        root.geometry("1050x760")
        root.minsize(850, 620)

        self._build_interface()
        if configuration_path is not None:
            self._load_configuration(configuration_path, show_success=False)

    def _build_interface(self) -> None:
        container = ttk.Frame(self.root, padding=12)
        container.pack(fill="both", expand=True)

        ttk.Label(
            container,
            text="TSA Level 0: terminal ve J mesajlarını tanımla, NPG/NET eşleşmesini gör.",
            font=("TkDefaultFont", 12, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        config_bar = ttk.Frame(container)
        config_bar.pack(fill="x", pady=(0, 10))
        ttk.Button(config_bar, text="JSON Aç...", command=self._open_configuration).pack(side="left")
        ttk.Label(
            config_bar,
            text="Mode alanları boş bırakılırsa JTIDS Unit Participant ve None kullanılır.",
        ).pack(side="left", padx=10)

        forms = ttk.Frame(container)
        forms.pack(fill="x")
        forms.columnconfigure(0, weight=1)
        forms.columnconfigure(1, weight=1)

        terminal_frame = ttk.LabelFrame(forms, text="Terminal ekle", padding=10)
        terminal_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self._build_terminal_form(terminal_frame)

        message_frame = ttk.LabelFrame(forms, text="J mesajı ekle", padding=10)
        message_frame.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        self._build_message_form(message_frame)

        lists = ttk.Frame(container)
        lists.pack(fill="both", expand=True, pady=10)
        lists.columnconfigure(0, weight=1)
        lists.columnconfigure(1, weight=1)
        lists.rowconfigure(0, weight=1)

        terminal_list_frame = ttk.LabelFrame(lists, text="Terminaller", padding=6)
        terminal_list_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self.terminal_tree = ttk.Treeview(
            terminal_list_frame,
            columns=("name", "npg", "net", "primary", "secondary"),
            show="headings",
            height=6,
        )
        for column, title, width in (
            ("name", "Terminal", 105),
            ("npg", "NPG", 55),
            ("net", "NET", 55),
            ("primary", "Primary Mode", 175),
            ("secondary", "Secondary Mode", 190),
        ):
            self.terminal_tree.heading(column, text=title)
            self.terminal_tree.column(column, width=width, anchor="center")
        self.terminal_tree.pack(fill="both", expand=True)
        ttk.Button(
            terminal_list_frame,
            text="Seçili terminali sil",
            command=self._remove_terminal,
        ).pack(anchor="e", pady=(5, 0))

        message_list_frame = ttk.LabelFrame(lists, text="J mesajları", padding=6)
        message_list_frame.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        self.message_tree = ttk.Treeview(
            message_list_frame,
            columns=("sender", "words"),
            show="headings",
            height=6,
        )
        self.message_tree.heading("sender", text="Gönderen")
        self.message_tree.heading("words", text="J-word sayısı")
        self.message_tree.column("sender", width=150)
        self.message_tree.column("words", width=120, anchor="center")
        self.message_tree.pack(fill="both", expand=True)
        ttk.Button(
            message_list_frame,
            text="Seçili mesajı sil",
            command=self._remove_message,
        ).pack(anchor="e", pady=(5, 0))

        ttk.Button(
            container,
            text="Simülasyonu çalıştır",
            command=self._run_simulation,
        ).pack(anchor="w", pady=(0, 6))

        results_frame = ttk.LabelFrame(container, text="Sonuç", padding=6)
        results_frame.pack(fill="both", expand=True)
        self.results_text = tk.Text(results_frame, height=9, wrap="word", state="disabled")
        self.results_text.pack(fill="both", expand=True)
        ttk.Label(
            container,
            text="NPG/NET eşleşmesi, mesajın başarıyla iletildiğini veya alındığını göstermez.",
            foreground="#8a3b12",
        ).pack(anchor="w", pady=(6, 0))

    def _build_terminal_form(self, frame: ttk.LabelFrame) -> None:
        self.terminal_name = tk.StringVar()
        self.terminal_npg = tk.IntVar(value=1)
        self.terminal_net = tk.IntVar(value=1)
        self.primary_mode = tk.StringVar(value="JTIDS Unit Participant (2)")
        self.secondary_mode = tk.StringVar(value="None (0)")

        ttk.Label(frame, text="Ad").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.terminal_name, width=18).grid(row=1, column=0, sticky="ew", padx=(0, 6))
        ttk.Label(frame, text="NPG (0-511)").grid(row=0, column=1, sticky="w")
        ttk.Spinbox(frame, from_=0, to=511, textvariable=self.terminal_npg, width=8).grid(row=1, column=1, sticky="w", padx=(0, 6))
        ttk.Label(frame, text="NET (0-127)").grid(row=0, column=2, sticky="w")
        ttk.Spinbox(frame, from_=0, to=127, textvariable=self.terminal_net, width=8).grid(row=1, column=2, sticky="w")

        ttk.Label(frame, text="Primary Mode").grid(row=2, column=0, sticky="w", pady=(7, 0))
        ttk.Combobox(
            frame,
            textvariable=self.primary_mode,
            values=list(PRIMARY_MODE_LABELS),
            state="readonly",
        ).grid(row=3, column=0, sticky="ew", padx=(0, 6))
        ttk.Label(frame, text="Secondary Mode").grid(row=2, column=1, sticky="w", pady=(7, 0))
        ttk.Combobox(
            frame,
            textvariable=self.secondary_mode,
            values=list(SECONDARY_MODE_LABELS),
            state="readonly",
        ).grid(row=3, column=1, columnspan=2, sticky="ew")
        ttk.Button(frame, text="Terminal ekle", command=self._add_terminal).grid(
            row=4, column=0, sticky="w", pady=(9, 0)
        )
        frame.columnconfigure(0, weight=1)

    def _build_message_form(self, frame: ttk.LabelFrame) -> None:
        self.message_sender = tk.StringVar()
        self.message_word_count = tk.StringVar(value="1")

        ttk.Label(frame, text="Gönderen terminal").grid(row=0, column=0, sticky="w")
        self.sender_combo = ttk.Combobox(
            frame,
            textvariable=self.message_sender,
            state="readonly",
            width=24,
        )
        self.sender_combo.grid(row=1, column=0, sticky="ew", padx=(0, 8))
        ttk.Label(frame, text="J-word sayısı").grid(row=0, column=1, sticky="w")
        ttk.Entry(frame, textvariable=self.message_word_count, width=12).grid(
            row=1, column=1, sticky="w"
        )
        ttk.Button(frame, text="J mesajı ekle", command=self._add_message).grid(
            row=2, column=0, sticky="w", pady=(9, 0)
        )
        ttk.Label(
            frame,
            text="Pozitif tam sayı gir. Bu soyut boyuttur; gerçek J içeriği kodlanmaz.",
            wraplength=360,
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(8, 0))
        frame.columnconfigure(0, weight=1)

    def _add_terminal(self) -> None:
        try:
            terminal = Terminal(
                name=self.terminal_name.get(),
                npg_number=self.terminal_npg.get(),
                net_number=self.terminal_net.get(),
                primary_mode=PRIMARY_MODE_LABELS[self.primary_mode.get()],
                secondary_mode=SECONDARY_MODE_LABELS[self.secondary_mode.get()],
            )
        except (KeyError, tk.TclError, ValueError) as error:
            messagebox.showerror("Terminal eklenemedi", str(error), parent=self.root)
            return

        if any(existing.name == terminal.name for existing in self.terminals):
            messagebox.showerror(
                "Terminal eklenemedi",
                f"'{terminal.name}' adlı terminal zaten var.",
                parent=self.root,
            )
            return

        self.terminals.append(terminal)
        self._refresh_terminal_list()
        self.terminal_name.set("")

    def _add_message(self) -> None:
        sender = next(
            (terminal for terminal in self.terminals if terminal.name == self.message_sender.get()),
            None,
        )
        if sender is None:
            messagebox.showerror("Mesaj eklenemedi", "Önce bir gönderen terminal seç.", parent=self.root)
            return

        try:
            word_count = int(self.message_word_count.get())
            message = JMessage(sender=sender, j_word_count=word_count)
        except (tk.TclError, TypeError, ValueError) as error:
            messagebox.showerror("Mesaj eklenemedi", str(error), parent=self.root)
            return

        self.messages.append(message)
        self._refresh_message_list()

    def _remove_terminal(self) -> None:
        selection = self.terminal_tree.selection()
        if not selection:
            return
        name = selection[0]
        if any(message.sender.name == name for message in self.messages):
            messagebox.showwarning(
                "Terminal kullanılıyor",
                "Bu terminal bir mesajın göndericisi. Önce o mesajları sil.",
                parent=self.root,
            )
            return
        self.terminals = [terminal for terminal in self.terminals if terminal.name != name]
        self._refresh_terminal_list()

    def _remove_message(self) -> None:
        selection = self.message_tree.selection()
        if not selection:
            return
        index = int(selection[0])
        self.messages.pop(index)
        self._refresh_message_list()

    def _open_configuration(self) -> None:
        path = filedialog.askopenfilename(
            title="TSA Level 0 JSON yapılandırması aç",
            filetypes=(("JSON dosyaları", "*.json"), ("Tüm dosyalar", "*.*")),
            parent=self.root,
        )
        if path:
            self._load_configuration(Path(path), show_success=True)

    def _load_configuration(self, path: Path, show_success: bool) -> None:
        if (self.terminals or self.messages) and not messagebox.askyesno(
            "Yapılandırmayı değiştir",
            "Mevcut terminal ve mesaj listeleri seçilen JSON ile değiştirilecek. Devam edilsin mi?",
            parent=self.root,
        ):
            return

        try:
            configuration: Level0Configuration = load_configuration(path)
        except ValueError as error:
            messagebox.showerror("Yapılandırma yüklenemedi", str(error), parent=self.root)
            return

        self.terminals = list(configuration.terminals)
        self.messages = list(configuration.messages)
        self._refresh_terminal_list()
        self._refresh_message_list()
        self._clear_results()
        if show_success:
            messagebox.showinfo("Yapılandırma yüklendi", path.name, parent=self.root)

    def _refresh_terminal_list(self) -> None:
        for item in self.terminal_tree.get_children():
            self.terminal_tree.delete(item)
        for terminal in self.terminals:
            self.terminal_tree.insert(
                "",
                "end",
                iid=terminal.name,
                values=(
                    terminal.name,
                    terminal.npg_number,
                    terminal.net_number,
                    self._primary_mode_label(terminal.primary_mode),
                    self._secondary_mode_label(terminal.secondary_mode),
                ),
            )
        names = [terminal.name for terminal in self.terminals]
        self.sender_combo["values"] = names
        if self.message_sender.get() not in names:
            self.message_sender.set(names[0] if names else "")

    def _refresh_message_list(self) -> None:
        for item in self.message_tree.get_children():
            self.message_tree.delete(item)
        for index, message in enumerate(self.messages):
            self.message_tree.insert(
                "",
                "end",
                iid=str(index),
                values=(message.sender.name, message.j_word_count),
            )

    def _run_simulation(self) -> None:
        if not self.messages:
            messagebox.showinfo("Mesaj yok", "Simülasyonu çalıştırmak için en az bir J mesajı ekle.", parent=self.root)
            return

        results = run_level0_simulation(self.terminals, self.messages)
        lines = []
        for index, result in enumerate(results, start=1):
            message = result.signal_message.j_message
            header = result.signal_message.header
            transmitter = result.transmitter_parameters
            matching_names = ", ".join(terminal.name for terminal in result.matching_terminals) or "Yok"
            lines.extend(
                (
                    f"Signal Message {index}",
                    f"  Gönderen: {message.sender.name}",
                    f"  J-word sayısı: {message.j_word_count}",
                    (
                        "  Transmitter: TSA {tsa}, Primary {primary}, Secondary {secondary}, "
                        "Sync State {sync}, Network Sync ID {sync_id}"
                    ).format(
                        tsa=transmitter.tsa_level,
                        primary=self._primary_mode_label(transmitter.primary_mode),
                        secondary=self._secondary_mode_label(transmitter.secondary_mode),
                        sync=f"Fine ({transmitter.synchronization_state})",
                        sync_id=transmitter.network_sync_id,
                    ),
                    f"  Ağ kimliği: NPG {header.npg_number}, NET {header.net_number}",
                    f"  NPG/NET eşleşen terminaller (gönderen dahil): {matching_names}",
                    "",
                )
            )
        lines.append("Eşleşme, başarılı radyo iletimi veya mesajın alındığı anlamına gelmez.")
        self._set_results("\n".join(lines))

    def _clear_results(self) -> None:
        self._set_results("")

    def _set_results(self, text: str) -> None:
        self.results_text.configure(state="normal")
        self.results_text.delete("1.0", "end")
        self.results_text.insert("1.0", text)
        self.results_text.configure(state="disabled")

    @staticmethod
    def _primary_mode_label(mode: PrimaryMode) -> str:
        return next(label for label, value in PRIMARY_MODE_LABELS.items() if value == mode)

    @staticmethod
    def _secondary_mode_label(mode: SecondaryMode) -> str:
        return next(label for label, value in SECONDARY_MODE_LABELS.items() if value == mode)


def launch(configuration_path: Path | None = None) -> None:
    root = tk.Tk()
    Level0App(root, configuration_path)
    root.mainloop()
