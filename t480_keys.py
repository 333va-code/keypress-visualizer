#!/usr/bin/env python3
import asyncio
import sys
from dataclasses import dataclass
from typing import Optional

import evdev
from evdev import ecodes
from PySide6.QtCore import Qt, QRectF, QSize, Signal, QObject
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget


BG_COLOR = QColor("#15111e")
ACCENT_COLOR = QColor("#8f6fe8")


@dataclass(frozen=True)
class KeyDef:
    code: Optional[int]
    label: str
    x: float
    y: float
    w: float
    h: float = 1.0


def build_t480_layout() -> list[KeyDef]:
    keys: list[KeyDef] = []

    # Row 0: Function row (16.5u total width, half-height 0.65u)
    fh = 0.65
    r0 = [
        (ecodes.KEY_ESC, "Esc", 1.15),
        (ecodes.KEY_F1, "F1", 0.96),
        (ecodes.KEY_F2, "F2", 0.96),
        (ecodes.KEY_F3, "F3", 0.96),
        (ecodes.KEY_F4, "F4", 0.96),
        (ecodes.KEY_F5, "F5", 0.96),
        (ecodes.KEY_F6, "F6", 0.96),
        (ecodes.KEY_F7, "F7", 0.96),
        (ecodes.KEY_F8, "F8", 0.96),
        (ecodes.KEY_F9, "F9", 0.96),
        (ecodes.KEY_F10, "F10", 0.96),
        (ecodes.KEY_F11, "F11", 0.96),
        (ecodes.KEY_F12, "F12", 0.96),
        (ecodes.KEY_HOME, "Home", 0.96),
        (ecodes.KEY_END, "End", 0.96),
        (ecodes.KEY_INSERT, "Ins", 0.96),
        (ecodes.KEY_DELETE, "Del", 0.95),
    ]
    cx = 0.0
    for code, label, w in r0:
        keys.append(KeyDef(code, label, cx, 0.0, w, fh))
        cx += w

    # Row 1: Number row (15.0u)
    y = fh
    r1 = [
        (ecodes.KEY_GRAVE, "~", 1.0),
        (ecodes.KEY_1, "1", 1.0),
        (ecodes.KEY_2, "2", 1.0),
        (ecodes.KEY_3, "3", 1.0),
        (ecodes.KEY_4, "4", 1.0),
        (ecodes.KEY_5, "5", 1.0),
        (ecodes.KEY_6, "6", 1.0),
        (ecodes.KEY_7, "7", 1.0),
        (ecodes.KEY_8, "8", 1.0),
        (ecodes.KEY_9, "9", 1.0),
        (ecodes.KEY_0, "0", 1.0),
        (ecodes.KEY_MINUS, "-", 1.0),
        (ecodes.KEY_EQUAL, "=", 1.0),
        (ecodes.KEY_BACKSPACE, "Bksp", 2.0),
    ]
    cx = 0.0
    for code, label, w in r1:
        keys.append(KeyDef(code, label, cx, y, w, 1.0))
        cx += w

    # Row 2: QWERTY row (15.0u)
    y += 1.0
    r2 = [
        (ecodes.KEY_TAB, "Tab", 1.5),
        (ecodes.KEY_Q, "Q", 1.0),
        (ecodes.KEY_W, "W", 1.0),
        (ecodes.KEY_E, "E", 1.0),
        (ecodes.KEY_R, "R", 1.0),
        (ecodes.KEY_T, "T", 1.0),
        (ecodes.KEY_Y, "Y", 1.0),
        (ecodes.KEY_U, "U", 1.0),
        (ecodes.KEY_I, "I", 1.0),
        (ecodes.KEY_O, "O", 1.0),
        (ecodes.KEY_P, "P", 1.0),
        (ecodes.KEY_LEFTBRACE, "[", 1.0),
        (ecodes.KEY_RIGHTBRACE, "]", 1.0),
        (ecodes.KEY_BACKSLASH, "\\", 1.5),
    ]
    cx = 0.0
    for code, label, w in r2:
        keys.append(KeyDef(code, label, cx, y, w, 1.0))
        cx += w

    # Row 3: Home row (15.0u)
    y += 1.0
    r3 = [
        (ecodes.KEY_CAPSLOCK, "Caps", 1.75),
        (ecodes.KEY_A, "A", 1.0),
        (ecodes.KEY_S, "S", 1.0),
        (ecodes.KEY_D, "D", 1.0),
        (ecodes.KEY_F, "F", 1.0),
        (ecodes.KEY_G, "G", 1.0),
        (ecodes.KEY_H, "H", 1.0),
        (ecodes.KEY_J, "J", 1.0),
        (ecodes.KEY_K, "K", 1.0),
        (ecodes.KEY_L, "L", 1.0),
        (ecodes.KEY_SEMICOLON, ";", 1.0),
        (ecodes.KEY_APOSTROPHE, "'", 1.0),
        (ecodes.KEY_ENTER, "Enter", 2.25),
    ]
    cx = 0.0
    for code, label, w in r3:
        keys.append(KeyDef(code, label, cx, y, w, 1.0))
        cx += w

    # Row 4: Shift row (15.0u)
    y += 1.0
    r4 = [
        (ecodes.KEY_LEFTSHIFT, "Shift", 2.25),
        (ecodes.KEY_Z, "Z", 1.0),
        (ecodes.KEY_X, "X", 1.0),
        (ecodes.KEY_C, "C", 1.0),
        (ecodes.KEY_V, "V", 1.0),
        (ecodes.KEY_B, "B", 1.0),
        (ecodes.KEY_N, "N", 1.0),
        (ecodes.KEY_M, "M", 1.0),
        (ecodes.KEY_COMMA, ",", 1.0),
        (ecodes.KEY_DOT, ".", 1.0),
        (ecodes.KEY_SLASH, "/", 1.0),
        (ecodes.KEY_RIGHTSHIFT, "Shift", 2.75),
    ]
    cx = 0.0
    for code, label, w in r4:
        keys.append(KeyDef(code, label, cx, y, w, 1.0))
        cx += w

    # Row 5: Bottom modifiers + ThinkPad T480 inverted-T arrow cluster (15.0u)
    y += 1.0
    r5_main = [
        (ecodes.KEY_FN, "Fn", 1.0),
        (ecodes.KEY_LEFTCTRL, "Ctrl", 1.25),
        (ecodes.KEY_LEFTMETA, "Super", 1.0),
        (ecodes.KEY_LEFTALT, "Alt", 1.25),
        (ecodes.KEY_SPACE, "", 4.5),
        (ecodes.KEY_RIGHTALT, "Alt", 1.0),
        (ecodes.KEY_SYSRQ, "PrtSc", 1.0),
        (ecodes.KEY_RIGHTCTRL, "Ctrl", 1.0),
    ]
    cx = 0.0
    for code, label, w in r5_main:
        keys.append(KeyDef(code, label, cx, y, w, 1.0))
        cx += w

    # Arrow cluster (cx == 12.0, width 3.0u, split into two 0.5u rows)
    ah = 0.5
    keys.extend([
        KeyDef(ecodes.KEY_PAGEUP, "PgUp", 12.0, y, 1.0, ah),
        KeyDef(ecodes.KEY_UP, "↑", 13.0, y, 1.0, ah),
        KeyDef(ecodes.KEY_PAGEDOWN, "PgDn", 14.0, y, 1.0, ah),
        KeyDef(ecodes.KEY_LEFT, "←", 12.0, y + ah, 1.0, ah),
        KeyDef(ecodes.KEY_DOWN, "↓", 13.0, y + ah, 1.0, ah),
        KeyDef(ecodes.KEY_RIGHT, "→", 14.0, y + ah, 1.0, ah),
    ])

    return keys


class KeySignalBridge(QObject):
    key_changed = Signal(int, bool)


class KeyboardWidget(QWidget):
    def __init__(self, keys: list[KeyDef]) -> None:
        super().__init__()
        self.keys = keys
        self.pressed: set[int] = set()
        self.total_w = max(k.x + k.w for k in keys)
        self.total_h = max(k.y + k.h for k in keys)
        self.setMinimumSize(QSize(680, 260))

    def set_key_state(self, code: int, is_down: bool) -> None:
        changed = (code not in self.pressed) if is_down else (code in self.pressed)
        if not changed:
            return
        if is_down:
            self.pressed.add(code)
        else:
            self.pressed.discard(code)
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), BG_COLOR)

        pad = 12.0
        avail_w = max(1.0, self.width() - pad * 2)
        avail_h = max(1.0, self.height() - pad * 2)
        unit = min(avail_w / self.total_w, avail_h / self.total_h)

        ox = (self.width() - self.total_w * unit) / 2.0
        oy = (self.height() - self.total_h * unit) / 2.0
        gap = max(2.0, unit * 0.08)

        pen = QPen(ACCENT_COLOR, max(1.5, unit * 0.04))
        painter.setPen(pen)

        base_font = QFont("DejaVu Sans Mono", max(6, int(unit * 0.28)), QFont.Weight.Bold)
        small_font = QFont("DejaVu Sans Mono", max(5, int(unit * 0.19)), QFont.Weight.Bold)

        for key in self.keys:
            rect = QRectF(
                ox + key.x * unit + gap / 2.0,
                oy + key.y * unit + gap / 2.0,
                key.w * unit - gap,
                key.h * unit - gap,
            )
            is_pressed = key.code is not None and key.code in self.pressed

            painter.setBrush(ACCENT_COLOR if is_pressed else BG_COLOR)
            painter.drawRect(rect)

            if key.label:
                painter.setFont(small_font if len(key.label) > 2 else base_font)
                painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, key.label)


def find_keyboards() -> list[evdev.InputDevice]:
    devices = []
    for path in evdev.list_devices():
        try:
            dev = evdev.InputDevice(path)
            caps = dev.capabilities()
            if ecodes.EV_KEY in caps and ecodes.KEY_A in caps[ecodes.EV_KEY]:
                devices.append(dev)
            else:
                dev.close()
        except OSError:
            continue
    return devices


async def watch_device(dev: evdev.InputDevice, bridge: KeySignalBridge) -> None:
    try:
        async for event in dev.async_read_loop():
            if event.type == ecodes.EV_KEY and event.value in (0, 1):
                bridge.key_changed.emit(event.code, event.value == 1)
    except OSError:
        pass
    finally:
        dev.close()


async def run_evdev_loop(bridge: KeySignalBridge) -> None:
    devices = find_keyboards()
    if not devices:
        print(
            "No readable keyboard devices found in /dev/input/event*.\n"
            "Add your user to the 'input' group and re-login:\n"
            "  sudo usermod -aG input $USER",
            file=sys.stderr,
        )
        return
    await asyncio.gather(*(watch_device(dev, bridge) for dev in devices))


def main() -> None:
    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("t480-keys")
    window.resize(900, 340)

    widget = KeyboardWidget(build_t480_layout())
    window.setCentralWidget(widget)
    window.show()

    bridge = KeySignalBridge()
    bridge.key_changed.connect(widget.set_key_state)

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.create_task(run_evdev_loop(bridge))

    from PySide6.QtCore import QTimer
    timer = QTimer()
    timer.timeout.connect(lambda: loop.run_until_complete(asyncio.sleep(0)))
    timer.start(4)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
