from __future__ import annotations

import time


def deliver_text(text: str, mode: str = "paste", restore_clipboard: bool = True) -> None:
    """Put text where the cursor already is, in any app or website."""
    if not text:
        return
    if mode == "type":
        from pynput.keyboard import Controller

        Controller().type(text)
        return

    import pyperclip

    previous = None
    if restore_clipboard:
        try:
            previous = pyperclip.paste()
        except Exception:
            previous = None
    pyperclip.copy(text)
    if mode == "clipboard":
        return

    time.sleep(0.08)
    from pynput.keyboard import Controller, Key

    keyboard = Controller()
    with keyboard.pressed(Key.ctrl):
        keyboard.press("v")
        keyboard.release("v")
    if restore_clipboard and previous is not None:
        time.sleep(0.35)
        try:
            pyperclip.copy(previous)
        except Exception:
            pass
