from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def test_required_icons_exist_and_are_not_empty():
    required = [
        "icon.png",
        "icon.ico",
        "icon.icns",
        "icon-shadow.png",
        "tray-idle.png",
        "tray-recording.png",
        "tray-processing.png",
        "hero.png",
        "social-preview.png",
        "favicon.ico",
        "favicon-32x32.png",
        "favicon-16x16.png",
        "apple-touch-icon.png",
    ]
    for name in required:
        path = ASSETS / name
        assert path.exists(), name
        assert path.stat().st_size > 0, name


def test_icon_dimensions():
    assert Image.open(ASSETS / "icon.png").size == (1024, 1024)
    assert Image.open(ASSETS / "hero.png").size == (1280, 640)
    assert Image.open(ASSETS / "social-preview.png").size == (1280, 640)
    for state in ("idle", "recording", "processing"):
        assert Image.open(ASSETS / f"tray-{state}.png").size == (256, 256)


def test_windows_ico_has_multiple_sizes():
    with Image.open(ASSETS / "icon.ico") as icon:
        sizes = icon.ico.sizes()
    assert (16, 16) in sizes
    assert (32, 32) in sizes
    assert (256, 256) in sizes


def test_favicon_files_exist_with_browser_sizes():
    root_favicon = ROOT / "favicon.ico"
    assert root_favicon.exists()
    assert root_favicon.stat().st_size > 0
    with Image.open(root_favicon) as favicon:
        sizes = favicon.ico.sizes()
    assert (16, 16) in sizes
    assert (32, 32) in sizes
    assert (48, 48) in sizes
    assert Image.open(ASSETS / "favicon-32x32.png").size == (32, 32)
    assert Image.open(ASSETS / "favicon-16x16.png").size == (16, 16)
    assert Image.open(ASSETS / "apple-touch-icon.png").size == (180, 180)
