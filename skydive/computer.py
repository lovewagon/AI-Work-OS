from pathlib import Path
from datetime import datetime
import pyautogui

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.15

class Computer:
    def screenshot(self, directory: str = "data/screenshots") -> str:
        folder = Path(directory)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"screen-{datetime.now():%Y%m%d-%H%M%S}.png"
        pyautogui.screenshot().save(path)
        return str(path)

    def click(self, x: int, y: int) -> None:
        pyautogui.click(x=x, y=y)

    def type_text(self, text: str) -> None:
        if len(text) > 2000:
            raise ValueError("Text exceeds 2000-character safety limit")
        pyautogui.write(text, interval=0.01)

    def hotkey(self, keys: list[str]) -> None:
        allowed = {"ctrl", "alt", "shift", "tab", "enter", "esc", "a", "c", "v", "x", "z", "s"}
        if not keys or len(keys) > 4 or any(k.lower() not in allowed for k in keys):
            raise ValueError("Hotkey is not in the permitted set")
        pyautogui.hotkey(*keys)
