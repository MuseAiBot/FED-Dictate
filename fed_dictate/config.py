from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path


def app_data_dir() -> Path:
    """Return the per-user folder for config, history, and downloaded models."""
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    path = base / "FED Dictate"
    path.mkdir(parents=True, exist_ok=True)
    return path


DEFAULT_DICTIONARY = {
    "git fed": "Git-FED",
    "fed promptly": "FedPromptly",
    "fed os": "FED-OS",
    "muse three": "Muse3",
    "muse ai": "Muse AI",
    "desktop buddy three": "Desktop Buddy 3",
}


@dataclass
class Settings:
    model: str = "small.en"
    language: str = "en"
    hotkey: str = "<ctrl>+<alt>+<space>"
    paste_mode: str = "paste"  # paste | type | clipboard
    restore_clipboard: bool = True
    start_minimized: bool = False
    dictionary: dict[str, str] = field(default_factory=lambda: dict(DEFAULT_DICTIONARY))

    @property
    def path(self) -> Path:
        return app_data_dir() / "config.json"

    @classmethod
    def load(cls) -> "Settings":
        path = app_data_dir() / "config.json"
        if not path.exists():
            settings = cls()
            settings.save()
            return settings
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            known = {key: value for key, value in data.items() if key in cls.__dataclass_fields__}
            settings = cls(**known)
            merged = dict(DEFAULT_DICTIONARY)
            merged.update(settings.dictionary or {})
            settings.dictionary = merged
            return settings
        except Exception:
            return cls()

    def save(self) -> None:
        self.path.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
