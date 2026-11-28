# MB OS

**MB OS** is a Python-powered desktop environment for Raspberry Pi OS (64-bit), built on Linux with PySide6.

Linux remains responsible for the kernel, device drivers, networking, and hardware security. MB OS provides its own desktop shell and applications.

## Current prototype

- Desktop workspace with a multi-window manager
- Bottom taskbar and application launcher
- MB Files: browse folders and files
- MB Terminal: execute commands as the logged-in Linux user
- MB Settings: basic system information
- About MB OS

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

## Roadmap

1. Desktop icons, wallpaper selection, and drag-and-drop
2. File operations, previews, and search
3. Persistent themes and settings
4. Notifications, sound, and network status
5. Login/startup integration and a dedicated Raspberry Pi OS image
