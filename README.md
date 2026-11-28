# MB OS

**MB OS** is a Python-powered desktop environment for Raspberry Pi OS (64-bit), built on Linux with PySide6.

Linux remains responsible for the kernel, device drivers, networking, and hardware security. MB OS provides its own desktop shell and applications.

## Current prototype

- Multi-window desktop workspace with animated window opening
- Draggable desktop shortcuts for Files, Terminal, Settings, and About
- Searchable MB application launcher
- Persistent wallpaper selection
- Bottom taskbar with active-window buttons
- Notification center and optional system-tray menu
- Basic network and battery status (availability depends on Linux system services)
- MB Files, MB Terminal, MB Settings, and About MB OS

## Install on Raspberry Pi OS

From the repository directory:

```bash
chmod +x run.sh scripts/install_pi.sh
./scripts/install_pi.sh
./run.sh
```

Do not run MB OS with sudo. Test it alongside the normal Raspberry Pi desktop until the MB OS session is mature.

## Development

Python 3.11+ and PySide6 6.7+ are recommended.

```bash
python3 -m pip install -r requirements.txt
python3 main.py
```

## Notes

- Wallpaper selection is saved in the user's desktop settings.
- Network status uses NetworkManager's `nmcli` command when available.
- Battery status is read from Linux power-supply information when the device exposes it.
- The system tray is shown only when the active desktop environment provides a system tray.
- MB Terminal runs commands with the permissions of the logged-in user. Do not launch MB OS as root.

## Roadmap

1. File operations, previews, and search
2. Persistent theme controls and appearance settings
3. Real audio controls and richer network controls
4. Login/startup integration and a dedicated Raspberry Pi OS image
