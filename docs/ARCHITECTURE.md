# Architecture

FED Dictate has no Space, backend, server, database, or account system.

```text
GitHub repository
  source + icons + build workflow
              |
              v
GitHub Actions on windows-latest
  verify icons -> run tests -> PyInstaller
              |
              v
FED-Dictate.exe
  interface + tray + global hotkey
  microphone capture
  local faster-whisper model
  dictionary cleanup
  paste or type at the cursor
```

The first transcription downloads the selected Whisper model into
`%APPDATA%\FED Dictate\models`. Later transcriptions run offline on the CPU.

The model is intentionally not committed to the repository. Keeping it out of
Git keeps clones small and lets each user choose tiny, base, small, or medium
English models from the interface.
