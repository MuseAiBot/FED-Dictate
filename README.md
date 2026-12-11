# FED Dictate

![FED Dictate](assets/hero.png)

**Talk anywhere on Windows. Local Whisper. No account, no cloud, no rate limit.**

FED Dictate is a standalone desktop speech-to-text app. It is not a browser
extension, it has no backend, and it does not send your voice to a server.
Press the global hotkey, talk, press it again, and the transcript is pasted
into whatever app or website field already has your cursor.

## Why this exists

Browser dictation extensions rate-limit you, demand subscriptions, or stop
working in the middle of real work. FED Dictate runs the speech model on your
own computer instead. Once the model has downloaded, dictation works offline
for as long as you want to talk.

## Features

- Global hotkey: **Ctrl+Alt+Space** to start and stop dictation anywhere
- Local Whisper transcription with `faster-whisper`, CPU int8 by default
- Model choices: `tiny.en`, `base.en`, `small.en` (default), `medium.en`
- Paste-at-cursor delivery, with clipboard restore
- Type-it-out fallback for apps and sites that block pasting
- Clipboard-only mode when you want to place the text yourself
- System tray icon with idle, recording, and processing states
- Custom dictionary for names like Git-FED, FedPromptly, FED-OS, and Muse3
- Local transcript history in your app data folder
- Dark interface with a live microphone level meter

## Icons

![FED Dictate icon](assets/icon.png)

The repository ships every icon the desktop build needs:

| File | Purpose |
| --- | --- |
| `assets/icon.png` | 1024x1024 master icon and README icon |
| `assets/icon.ico` | Windows executable and installer icon, 16px through 256px |
| `assets/icon.icns` | macOS icon for future desktop builds |
| `favicon.ico` | Browser favicon at the repository root for GitHub Pages |
| `assets/favicon.ico` | Browser favicon, 16px through 64px |
| `assets/favicon-32x32.png` | 32px PNG favicon |
| `assets/favicon-16x16.png` | 16px PNG favicon |
| `assets/apple-touch-icon.png` | 180px Apple touch icon |
| `assets/tray-idle.png` | System tray, ready |
| `assets/tray-recording.png` | System tray, listening |
| `assets/tray-processing.png` | System tray, transcribing |
| `assets/hero.png` | README and project banner |
| `assets/social-preview.png` | GitHub social preview image |
| `assets/icon-shadow.png` | Store and listing artwork |

Regenerate all of them with:

```powershell
python scripts/make_icons.py
```

## Download the Windows app

Open the repository **Actions** tab, run **Build Windows desktop app**, and
download the `FED-Dictate-Windows` artifact. It contains `FED-Dictate.exe`.

Tagged releases also attach the executable to the GitHub release.

On first launch, Windows may ask for microphone permission for FED Dictate.
That is a local Windows permission. The first transcription downloads the
selected Whisper model once into your app data folder. After that, FED Dictate
works offline.

## Run from source

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

## Build the executable yourself

```powershell
pip install -r requirements-dev.txt
pyinstaller --noconfirm fed-dictate.spec
```

The executable is written to `dist/FED-Dictate.exe`.

## How it works

```text
Ctrl+Alt+Space
      |
      v
Microphone capture (16 kHz mono, local)
      |
      v
faster-whisper on your CPU (offline after model download)
      |
      v
Dictionary cleanup (Git-FED, FedPromptly, Muse3, ...)
      |
      v
Paste or type at your cursor in any app or website
```

There is no Space, server, database, account system, or cloud speech API in
this design. The repository builds the desktop app, and the desktop app does
the work locally.

## Settings and data

Settings, downloaded models, and transcript history live in:

```text
%APPDATA%\FED Dictate\
```

Nothing in that folder is uploaded by FED Dictate.

## Project layout

```text
fed-dictate/
|-- .github/workflows/build-windows.yml
|-- .github/workflows/codeql.yml
|-- assets/                 icons, favicon, tray states, hero, social preview
|-- favicon.ico             browser favicon for GitHub Pages
|-- index.html              eye-catching GitHub Pages site
|-- config/                 example dictionary
|-- docs/                   architecture and building notes
|-- fed_dictate/            desktop application source
|-- installer/              optional Windows installer script
|-- scripts/make_icons.py   regenerates every icon
|-- tests/                  unit tests
|-- fed-dictate.spec        PyInstaller build definition
|-- requirements.txt
`-- run.py
```

## License

MIT. See [LICENSE](LICENSE).
