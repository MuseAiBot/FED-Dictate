from __future__ import annotations

import threading
from collections.abc import Callable

import numpy as np

from .config import Settings, app_data_dir
from .texttools import clean_transcript


class LocalTranscriber:
    """Whisper running on this computer. No account, cloud, or rate limit.

    The model downloads once on first use into the app data folder. After
    that, transcription is fully offline.
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._model = None
        self._model_name: str | None = None
        self._lock = threading.Lock()

    def _load_model(self, on_status: Callable[[str], None] | None = None):
        if self._model is not None and self._model_name == self.settings.model:
            return self._model
        if on_status:
            on_status(f"Loading {self.settings.model} model. First run downloads it once.")
        from faster_whisper import WhisperModel

        self._model = WhisperModel(
            self.settings.model,
            device="cpu",
            compute_type="int8",
            download_root=str(app_data_dir() / "models"),
        )
        self._model_name = self.settings.model
        return self._model

    def transcribe(
        self,
        audio: np.ndarray,
        on_status: Callable[[str], None] | None = None,
    ) -> str:
        if audio.size < 1600:  # under a tenth of a second
            return ""
        with self._lock:
            model = self._load_model(on_status)
            if on_status:
                on_status("Transcribing locally...")
            prompt_terms = ", ".join(sorted(set(self.settings.dictionary.values())))
            segments, _info = model.transcribe(
                audio,
                language=self.settings.language or None,
                beam_size=5,
                vad_filter=True,
                initial_prompt=prompt_terms or None,
            )
            text = " ".join(segment.text.strip() for segment in segments)
        return clean_transcript(text, self.settings.dictionary)
