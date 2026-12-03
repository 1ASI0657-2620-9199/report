"""Photograph an existing native application window, including its title/address bar."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import time
from zoneinfo import ZoneInfo

from PIL import ImageGrab
import win32con
import win32gui

OUTPUT = Path(__file__).resolve().parents[1] / 'evidencias/cloud-azure/ui'


def capture(title, name):
    windows = []
    def visit(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and title in win32gui.GetWindowText(hwnd):
            windows.append(hwnd)
    win32gui.EnumWindows(visit, None)
    if len(windows) != 1:
        raise RuntimeError(f'Expected one matching visible window; found {len(windows)}')
    hwnd = windows[0]
    win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
    win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 25, 20, 1600, 1000, win32con.SWP_SHOWWINDOW)
    try:
        try:
            win32gui.SetForegroundWindow(hwnd)
        except Exception:
            pass
        time.sleep(1)
        window_title = win32gui.GetWindowText(hwnd)
        if title not in window_title:
            raise RuntimeError('The active tab changed before the capture. Retry the intended view.')
        rectangle = win32gui.GetWindowRect(hwnd)
        output = OUTPUT / (name + '.png')
        OUTPUT.mkdir(parents=True, exist_ok=True)
        picture = ImageGrab.grab(bbox=rectangle, all_screens=True)
        if win32gui.GetWindowText(hwnd) != window_title:
            raise RuntimeError('The active tab changed during the capture. Retry the intended view.')
        picture.save(output)
        metadata = {'captured_at': datetime.now(ZoneInfo('America/Lima')).isoformat(),
                    'window_title': win32gui.GetWindowText(hwnd), 'window_class': win32gui.GetClassName(hwnd),
                    'method': 'PIL.ImageGrab of the actual visible native application window',
                    'rectangle': rectangle, 'image_size': picture.size, 'sha256': sha256(output.read_bytes()).hexdigest(),
                    'image_edited': False, 'ai_image_generation': False}
        output.with_suffix('.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
        print(output)
    finally:
        win32gui.SetWindowPos(hwnd, win32con.HWND_NOTOPMOST, 0, 0, 0, 0,
                              win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--title', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    capture(args.title, args.name)
