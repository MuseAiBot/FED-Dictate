from __future__ import annotations

import threading
from collections.abc import Callable

import numpy as np


class AudioRecorder:
    """Capture 16 kHz mono microphone audio, the format Whisper expects."""

    sample_rate = 16000

    def __init__(self, on_level: Callable[[float], None] | None = None) -> None:
        self.on_level = on_level
        self._blocks: list[np.ndarray] = []
        self._stream = None
        self._lock = threading.Lock()
        self.recording = False

    def start(self) -> None:
        if self.recording:
            return
        import sounddevice as sd

        with self._lock:
            self._blocks = []

        def callback(indata, frames, time_info, status) -> None:  # noqa: ANN001
            block = np.asarray(indata[:, 0], dtype=np.float32).copy()
            with self._lock:
                self._blocks.append(block)
            if self.on_level and block.size:
                level = float(np.sqrt(np.mean(np.square(block))))
                self.on_level(min(1.0, level * 8.0))

        self._stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
            callback=callback,
        )
        self._stream.start()
        self.recording = True

    def stop(self) -> np.ndarray:
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None
        self.recording = False
        with self._lock:
            blocks = self._blocks
            self._blocks = []
        if not blocks:
            return np.zeros(0, dtype=np.float32)
        return np.concatenate(blocks).astype(np.float32)

    @property
    def seconds(self) -> float:
        with self._lock:
            samples = sum(block.size for block in self._blocks)
        return samples / self.sample_rate
