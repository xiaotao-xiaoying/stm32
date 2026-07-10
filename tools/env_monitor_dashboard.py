import queue
import re
import threading
import time
import tkinter as tk
from tkinter import ttk

import serial
from serial.tools import list_ports


LINE_RE = re.compile(
    r"Light=(?P<light>\d+).*?Temp=(?P<temp>\d+).*?Limit=(?P<limit>\d+).*?Alarm=(?P<alarm>ON|OFF)",
    re.IGNORECASE,
)


class EnvMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("STM32 Env Monitor")
        self.root.geometry("860x560")
        self.root.minsize(760, 500)
        self.root.configure(bg="#101418")

        self.serial_port = None
        self.reader_thread = None
        self.stop_event = threading.Event()
        self.messages = queue.Queue()

        self.light_var = tk.StringVar(value="----")
        self.temp_var = tk.StringVar(value="----")
        self.limit_var = tk.StringVar(value="----")
        self.alarm_var = tk.StringVar(value="OFF")
        self.status_var = tk.StringVar(value="未连接")
        self.port_var = tk.StringVar(value="COM5")
        self.baud_var = tk.StringVar(value="9600")

        self._setup_style()
        self._build_ui()
        self.refresh_ports()
        self.root.after(100, self.process_messages)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#101418")
        style.configure("Panel.TFrame", background="#171d24")
        style.configure("TLabel", background="#101418", foreground="#dbe7f0")
        style.configure("Muted.TLabel", foreground="#8795a1", background="#101418")
        style.configure("Panel.TLabel", foreground="#dbe7f0", background="#171d24")
        style.configure("Value.TLabel", foreground="#f7fbff", background="#171d24", font=("Segoe UI", 28, "bold"))
        style.configure("Title.TLabel", foreground="#f7fbff", background="#101418", font=("Segoe UI", 22, "bold"))
        style.configure("Sub.TLabel", foreground="#9fb0bf", background="#101418", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10), padding=(12, 8))
        style.configure("TCombobox", padding=(6, 4))

    def _build_ui(self):
        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=24, pady=(22, 12))

        ttk.Label(header, text="STM32 环境监测上位机", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Light / Thermistor / Limit / Alarm 实时显示", style="Sub.TLabel").pack(anchor="w", pady=(4, 0))

        controls = ttk.Frame(self.root, style="Panel.TFrame")
        controls.pack(fill="x", padx=24, pady=(0, 18))
        controls.columnconfigure(6, weight=1)

        ttk.Label(controls, text="串口", style="Panel.TLabel").grid(row=0, column=0, padx=(16, 6), pady=14)
        self.port_box = ttk.Combobox(controls, textvariable=self.port_var, width=12, state="readonly")
        self.port_box.grid(row=0, column=1, padx=(0, 14), pady=14)

        ttk.Label(controls, text="波特率", style="Panel.TLabel").grid(row=0, column=2, padx=(0, 6), pady=14)
        self.baud_box = ttk.Combobox(controls, textvariable=self.baud_var, values=("9600", "115200"), width=10, state="readonly")
        self.baud_box.grid(row=0, column=3, padx=(0, 14), pady=14)

        ttk.Button(controls, text="刷新", command=self.refresh_ports).grid(row=0, column=4, padx=(0, 8), pady=14)
        self.connect_btn = ttk.Button(controls, text="连接", command=self.toggle_connection)
        self.connect_btn.grid(row=0, column=5, padx=(0, 12), pady=14)

        self.status_chip = tk.Label(
            controls,
            textvariable=self.status_var,
            bg="#26313c",
            fg="#dbe7f0",
            padx=14,
            pady=7,
            font=("Segoe UI", 10, "bold"),
        )
        self.status_chip.grid(row=0, column=6, sticky="e", padx=(0, 16), pady=14)

        cards = ttk.Frame(self.root)
        cards.pack(fill="x", padx=24)
        for col in range(4):
            cards.columnconfigure(col, weight=1)

        self.light_card = self._make_card(cards, "光照 Light", self.light_var, "ADC", 0)
        self.temp_card = self._make_card(cards, "热敏 Therm", self.temp_var, "ADC", 1)
        self.limit_card = self._make_card(cards, "报警阈值 Limit", self.limit_var, "Key 调节", 2)
        self.alarm_card = self._make_card(cards, "报警状态 Alarm", self.alarm_var, "蜂鸣器", 3)

        log_panel = ttk.Frame(self.root, style="Panel.TFrame")
        log_panel.pack(fill="both", expand=True, padx=24, pady=22)
        log_panel.columnconfigure(0, weight=1)
        log_panel.rowconfigure(1, weight=1)

        ttk.Label(log_panel, text="串口日志", style="Panel.TLabel", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, sticky="w", padx=16, pady=(14, 8)
        )
        self.log = tk.Text(
            log_panel,
            height=8,
            bg="#0c1116",
            fg="#c7d3df",
            insertbackground="#c7d3df",
            relief="flat",
            font=("Consolas", 10),
            padx=12,
            pady=10,
        )
        self.log.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))

    def _make_card(self, parent, title, variable, unit, column):
        frame = tk.Frame(parent, bg="#171d24", highlightthickness=1, highlightbackground="#26313c")
        frame.grid(row=0, column=column, sticky="nsew", padx=6)
        tk.Label(frame, text=title, bg="#171d24", fg="#9fb0bf", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=16, pady=(14, 2))
        tk.Label(frame, textvariable=variable, bg="#171d24", fg="#f7fbff", font=("Segoe UI", 28, "bold")).pack(anchor="w", padx=16)
        tk.Label(frame, text=unit, bg="#171d24", fg="#748392", font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(0, 14))
        return frame

    def refresh_ports(self):
        ports = [port.device for port in list_ports.comports()]
        if "COM5" not in ports:
            ports.insert(0, "COM5")
        self.port_box["values"] = ports
        if self.port_var.get() not in ports and ports:
            self.port_var.set(ports[0])

    def toggle_connection(self):
        if self.serial_port:
            self.disconnect()
        else:
            self.connect()

    def connect(self):
        try:
            self.stop_event.clear()
            self.serial_port = serial.Serial(self.port_var.get(), int(self.baud_var.get()), timeout=0.5)
            self.reader_thread = threading.Thread(target=self.read_serial, daemon=True)
            self.reader_thread.start()
            self.connect_btn.configure(text="断开")
            self.set_status("已连接", ok=True)
            self.append_log(f"[PC] Connected to {self.port_var.get()} @ {self.baud_var.get()}\n")
        except Exception as exc:
            self.serial_port = None
            self.set_status("连接失败", ok=False)
            self.append_log(f"[PC] Connect failed: {exc}\n")

    def disconnect(self):
        self.stop_event.set()
        if self.serial_port:
            try:
                self.serial_port.close()
            except Exception:
                pass
        self.serial_port = None
        self.connect_btn.configure(text="连接")
        self.set_status("未连接")
        self.append_log("[PC] Disconnected\n")

    def read_serial(self):
        while not self.stop_event.is_set() and self.serial_port:
            try:
                raw = self.serial_port.readline()
                if raw:
                    line = raw.decode("gbk", errors="replace").strip()
                    if line:
                        self.messages.put(line)
            except Exception as exc:
                self.messages.put(f"[PC] Serial error: {exc}")
                break
            time.sleep(0.01)

    def process_messages(self):
        while not self.messages.empty():
            line = self.messages.get()
            self.append_log(line + "\n")
            self.update_values(line)
        self.root.after(100, self.process_messages)

    def update_values(self, line):
        match = LINE_RE.search(line)
        if not match:
            return

        self.light_var.set(match.group("light"))
        self.temp_var.set(match.group("temp"))
        self.limit_var.set(match.group("limit"))
        alarm = match.group("alarm").upper()
        self.alarm_var.set(alarm)

        if alarm == "ON":
            self.alarm_card.configure(bg="#3a1d24", highlightbackground="#ec5f67")
            self.set_status("报警中", ok=False)
        else:
            self.alarm_card.configure(bg="#17241d", highlightbackground="#62c370")
            if self.serial_port:
                self.set_status("运行正常", ok=True)

    def set_status(self, text, ok=None):
        self.status_var.set(text)
        if ok is True:
            self.status_chip.configure(bg="#173b2a", fg="#d7ffe5")
        elif ok is False:
            self.status_chip.configure(bg="#4a1f27", fg="#ffe0e5")
        else:
            self.status_chip.configure(bg="#26313c", fg="#dbe7f0")

    def append_log(self, text):
        self.log.insert("end", text)
        self.log.see("end")

    def on_close(self):
        self.disconnect()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = EnvMonitorApp(root)
    root.mainloop()
