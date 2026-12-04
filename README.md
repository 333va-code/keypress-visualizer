# t480-keys

A lightweight, live keypress visualizer built with Python, `PySide6`, and `evdev` modeled after the US ANSI ThinkPad T480 keyboard layout. Designed to capture global keystrokes across Wayland/X11 sessions on Linux (tested on Debian 13 with KDE Plasma 6 / KWin).

## Features
- **Full 6-row ThinkPad T480 ANSI layout**, including the half-height function/navigation row and inverted-T `PgUp`/`PgDn` arrow cluster.
- **Global Wayland-compatible capture** via Linux `evdev` (`/dev/input/event*`).
- **Zero-animation instant feedback** with `#15111e` keycaps and `#8f6fe8` borders/fills.
- **Native desktop window** that integrates cleanly with KWin window rules and themes.

---

## Prerequisites

- **OS:** Debian / Ubuntu or any modern Linux distribution running Wayland or X11
- **Python:** 3.10+
- **Dependencies:** `PySide6` and `evdev`

Install the Python dependencies via `pip` (or your distribution's package manager):

```bash
pip install PySide6 evdev
```

*(On Debian 13+, if installing system-wide outside a virtual environment, you can also use `sudo apt install python3-pyside6.qtwidgets python3-pyside6.qtgui python3-pyside6.qtcore python3-evdev`.)*

---

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/<your-username>/t480-keys.git
   cd t480-keys
   ```

2. **Grant `/dev/input` read permissions:**
   Because Wayland restricts global keyboard sniffing at the display-server level, `t480-keys` reads raw input events from `/dev/input/event*`. Add your user to the `input` group:
   ```bash
   sudo usermod -aG input "$USER"
   ```
   > **Important:** You must **log out and log back in** (or reboot) for the new `input` group membership to apply to your graphical session. You can verify it took effect by running `id -nG` and confirming `input` is listed.

3. **Test from the terminal:**
   ```bash
   python3 t480_keys.py
   ```

---

## Launching from KDE Kickoff (Application Launcher)

To launch `t480-keys` directly from KDE Plasma's Kickoff menu without opening a terminal:

1. **Create an executable wrapper in `~/.local/bin`:**
   Replace `/path/to/t480-keys/t480_keys.py` with the actual path to your cloned repository:
   ```bash
   mkdir -p ~/.local/bin
   cat << 'EOF' > ~/.local/bin/t480-keys
   #!/usr/bin/env bash
   exec python3 /path/to/t480-keys/t480_keys.py
   EOF
   chmod +x ~/.local/bin/t480-keys
   ```
   *(If you installed dependencies inside a Python `venv`, replace `python3` with `/path/to/venv/bin/python`.)*

2. **Create a `.desktop` entry:**
   ```bash
   mkdir -p ~/.local/share/applications
   cat << EOF > ~/.local/share/applications/t480-keys.desktop
   [Desktop Entry]
   Type=Application
   Name=t480-keys
   Comment=ThinkPad T480 live keypress visualizer
   Exec=$HOME/.local/bin/t480-keys
   Icon=input-keyboard
   Terminal=false
   Categories=Utility;
   StartupNotify=true
   EOF
   ```

3. **Refresh KDE's application cache:**
   ```bash
   kbuildsycoca6 --noincremental
   ```

4. Open **Kickoff**, search for `t480-keys`, and click to launch.

---

## Troubleshooting

- **The window opens, but keys do not light up:**
  - Verify your active session has `input` group access by running `id -nG` in a terminal. If you just ran `usermod -aG input`, reboot or log out completely.
  - Check that `/dev/input/event*` nodes are readable by the `input` group (`ls -l /dev/input/event*`).
- **The `Fn` key does not light up:**
  - On ThinkPad hardware, the `Fn` key is intercepted at the embedded controller/firmware level and does not emit a standard Linux `EV_KEY` event unless remapped in BIOS/EC firmware.

---

## License

MIT
