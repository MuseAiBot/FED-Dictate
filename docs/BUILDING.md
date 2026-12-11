# Building

## GitHub Actions

Push this file tree to a GitHub repository, open **Actions**, and run
**Build Windows desktop app**. Download the `FED-Dictate-Windows` artifact
when the run finishes.

The workflow fails before building if any required icon or image is missing:
`icon.png`, `icon.ico`, `icon.icns`, all three tray states, `hero.png`, or
`social-preview.png`.

## Local Windows build

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python scripts/make_icons.py
pytest -q
pyinstaller --noconfirm fed-dictate.spec
```

Output: `dist/FED-Dictate.exe`.

## Optional installer

After building the executable, compile `installer/FEDDictate.iss` with Inno
Setup 6 to produce a conventional Windows installer.
