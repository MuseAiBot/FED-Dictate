from __future__ import annotations

import queue
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from . import APP_NAME, __version__
from .audio import AudioRecorder
from .config import Settings
from .history import save_transcript
from .paste import deliver_text
from .transcribe import LocalTranscriber

BG = "#0b1026"
PANEL = "#151b3d"
ACCENT = "#7c3aed"
CYAN = "#22d3ee"
TEXT = "#f8fafc"
MUTED = "#a5b4fc"


def asset_path(name: str) -> Path:
    """Find bundled assets both from source and inside the PyInstaller exe."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / "assets" / name


class FedDictateApp:
    def __init__(self) -> None:
        self.settings = Settings.load()
        self.events: queue.Queue[tuple[str, object]] = queue.Queue()
        self.recorder = AudioRecorder(on_level=lambda level: self.events.put(("level", level)))
        self.transcriber = LocalTranscriber(self.settings)
        self.busy = False
        self.tray_icon = None
        self.hotkey_listener = None

        self.root = tk.Tk()
        self.root.title(f"{APP_NAME} {__version__}")
        self.root.geometry("680x560")
        self.root.minsize(560, 460)
        self.root.configure(bg=BG)
        icon = asset_path("icon.png")
        if icon.exists():
            try:
                self._window_icon = tk.PhotoImage(file=str(icon))
                self.root.iconphoto(True, self._window_icon)
            except tk.TclError:
                pass
        self._build_ui()
        self._start_hotkey()
        self._start_tray()
        self.root.protocol("WM_DELETE_WINDOW", self.hide)
        self.root.after(80, self._poll_events)
        if self.settings.start_minimized:
            self.root.withdraw()

    def _build_ui(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=PANEL, background=PANEL, foreground=TEXT)

        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=24, pady=(22, 8))
        tk.Label(header, text="FED DICTATE", bg=BG, fg=TEXT, font=("Segoe UI", 26, "bold")).pack(anchor="w")
        tk.Label(
            header,
            text="Talk anywhere. Local Whisper. No account, no cloud, no rate limit.",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 11),
        ).pack(anchor="w", pady=(2, 0))

        self.status = tk.Label(
            self.root,
            text="Ready. Press Ctrl+Alt+Space anywhere, talk, press it again.",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 11, "bold"),
            padx=14,
            pady=12,
            wraplength=610,
            justify="left",
        )
        self.status.pack(fill="x", padx=24, pady=12)

        self.level = ttk.Progressbar(self.root, maximum=100, mode="determinate")
        self.level.pack(fill="x", padx=24)

        self.record_button = tk.Button(
            self.root,
            text="START DICTATION",
            command=self.toggle_recording,
            bg=ACCENT,
            fg="white",
            activebackground=CYAN,
            activeforeground=BG,
            font=("Segoe UI", 15, "bold"),
            relief="flat",
            padx=22,
            pady=14,
            cursor="hand2",
        )
        self.record_button.pack(pady=18)

        controls = tk.Frame(self.root, bg=BG)
        controls.pack(fill="x", padx=24)
        tk.Label(controls, text="Model", bg=BG, fg=MUTED).grid(row=0, column=0, sticky="w")
        self.model_var = tk.StringVar(value=self.settings.model)
        model_box = ttk.Combobox(
            controls,
            textvariable=self.model_var,
            values=("tiny.en", "base.en", "small.en", "medium.en"),
            state="readonly",
            width=16,
        )
        model_box.grid(row=0, column=1, padx=(8, 24), sticky="w")
        model_box.bind("<<ComboboxSelected>>", self._save_choices)

        tk.Label(controls, text="Deliver", bg=BG, fg=MUTED).grid(row=0, column=2, sticky="w")
        self.mode_var = tk.StringVar(value=self.settings.paste_mode)
        mode_box = ttk.Combobox(
            controls,
            textvariable=self.mode_var,
            values=("paste", "type", "clipboard"),
            state="readonly",
            width=14,
        )
        mode_box.grid(row=0, column=3, padx=(8, 0), sticky="w")
        mode_box.bind("<<ComboboxSelected>>", self._save_choices)

        tk.Label(self.root, text="Last transcript", bg=BG, fg=MUTED).pack(anchor="w", padx=24, pady=(18, 6))
        self.output = tk.Text(
            self.root,
            height=7,
            bg=PANEL,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            font=("Segoe UI", 11),
            padx=12,
            pady=10,
            wrap="word",
        )
        self.output.pack(fill="both", expand=True, padx=24, pady=(0, 22))

    def _save_choices(self, _event=None) -> None:
        self.settings.model = self.model_var.get()
        self.settings.paste_mode = self.mode_var.get()
        self.settings.save()
        self._set_status("Settings saved locally.")

    def _set_status(self, message: str) -> None:
        self.status.configure(text=message)

    def toggle_recording(self) -> None:
        if self.busy:
            return
        if self.recorder.recording:
            self._stop_and_transcribe()
        else:
            try:
                self.recorder.start()
            except Exception as exc:
                self._set_status(f"Microphone could not start: {exc}")
                return
            self.record_button.configure(text="STOP AND TYPE IT", bg="#dc2626")
            self._set_status("Listening... press Ctrl+Alt+Space again when you are done.")
            self._set_tray_state("recording")

    def _stop_and_transcribe(self) -> None:
        seconds = self.recorder.seconds
        audio = self.recorder.stop()
        self.busy = True
        self.record_button.configure(text="TRANSCRIBING...", bg=ACCENT, state="disabled")
        self._set_status("Transcribing on this computer...")
        self._set_tray_state("processing")

        def work() -> None:
            try:
                text = self.transcriber.transcribe(
                    audio,
                    on_status=lambda message: self.events.put(("status", message)),
                )
                if text:
                    save_transcript(text, seconds, self.settings.model)
                    deliver_text(text, self.settings.paste_mode, self.settings.restore_clipboard)
                self.events.put(("done", text))
            except Exception as exc:
                self.events.put(("error", str(exc)))

        threading.Thread(target=work, daemon=True).start()

    def _poll_events(self) -> None:
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "level":
                    self.level["value"] = float(value) * 100
                elif kind == "status":
                    self._set_status(str(value))
                elif kind == "toggle":
                    self.toggle_recording()
                elif kind == "show":
                    self.show()
                elif kind == "quit":
                    self.quit()
                    return
                elif kind == "done":
                    self.busy = False
                    self.level["value"] = 0
                    self.record_button.configure(text="START DICTATION", bg=ACCENT, state="normal")
                    text = str(value or "")
                    self.output.delete("1.0", "end")
                    self.output.insert("1.0", text)
                    self._set_status(
                        "Done. Text delivered at your cursor." if text else "No speech detected. Try again."
                    )
                    self._set_tray_state("idle")
                elif kind == "error":
                    self.busy = False
                    self.record_button.configure(text="START DICTATION", bg=ACCENT, state="normal")
                    self._set_status(f"Transcription failed: {value}")
                    self._set_tray_state("idle")
        except queue.Empty:
            pass
        self.root.after(80, self._poll_events)

    def _start_hotkey(self) -> None:
        try:
            from pynput import keyboard

            self.hotkey_listener = keyboard.GlobalHotKeys(
                {self.settings.hotkey: lambda: self.events.put(("toggle", None))}
            )
            self.hotkey_listener.start()
        except Exception:
            self.hotkey_listener = None

    def _tray_image(self, state: str):
        from PIL import Image

        path = asset_path(f"tray-{state}.png")
        if not path.exists():
            path = asset_path("icon.png")
        return Image.open(path)

    def _start_tray(self) -> None:
        try:
            import pystray

            menu = pystray.Menu(
                pystray.MenuItem("Show FED Dictate", lambda: self.events.put(("show", None)), default=True),
                pystray.MenuItem("Start / stop dictation", lambda: self.events.put(("toggle", None))),
                pystray.MenuItem("Quit", lambda: self.events.put(("quit", None))),
            )
            self.tray_icon = pystray.Icon(APP_NAME, self._tray_image("idle"), APP_NAME, menu)
            threading.Thread(target=self.tray_icon.run, daemon=True).start()
        except Exception:
            self.tray_icon = None

    def _set_tray_state(self, state: str) -> None:
        if self.tray_icon is not None:
            try:
                self.tray_icon.icon = self._tray_image(state)
            except Exception:
                pass

    def show(self) -> None:
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def hide(self) -> None:
        if self.tray_icon is not None:
            self.root.withdraw()
            self._set_status("FED Dictate is still running in the system tray.")
        else:
            self.quit()

    def quit(self) -> None:
        if self.recorder.recording:
            self.recorder.stop()
        if self.hotkey_listener is not None:
            self.hotkey_listener.stop()
        if self.tray_icon is not None:
            self.tray_icon.stop()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    FedDictateApp().run()
