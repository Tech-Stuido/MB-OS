import os
import subprocess
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QDateTime, QSettings, QPropertyAnimation
from PySide6.QtGui import QAction, QFont, QPixmap
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QMenu, QMdiArea, QMdiSubWindow, QFileDialog, QDialog,
    QLineEdit, QListWidget, QSystemTrayIcon, QApplication, QGraphicsOpacityEffect
)

from mbos.apps.files import FilesApp
from mbos.apps.settings import SettingsApp
from mbos.apps.terminal import TerminalApp
from mbos.apps.about import AboutApp


APP_STYLE = """
QWidget { color:#edf3fc; }
QPushButton { background:#25344b; color:#f4f7fc; border:1px solid #40536e; border-radius:9px; padding:8px 12px; }
QPushButton:hover { background:#354b69; }
QMenu { background:#1b2638; color:white; border:1px solid #40536e; }
QMenu::item { padding:8px 28px 8px 12px; }
QMenu::item:selected { background:#354b68; }
QLineEdit,QListWidget { background:#0d1420; color:#eaf1fb; border:1px solid #35445c; border-radius:7px; padding:7px; }
"""


class DesktopIcon(QPushButton):
    """A small draggable launcher icon on the desktop workspace."""
    def __init__(self, label, callback, parent):
        super().__init__(label, parent)
        self.callback = callback
        self._drag_origin = None
        self.setFixedSize(94, 70)
        self.setStyleSheet(
            "QPushButton { background:rgba(20,34,54,185); border:1px solid rgba(160,190,225,90); "
            "border-radius:10px; padding:5px; } QPushButton:hover { background:rgba(55,82,116,220); }"
        )
        self.clicked.connect(callback)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_origin = event.position().toPoint()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_origin is not None and event.buttons() & Qt.LeftButton:
            delta = event.position().toPoint() - self._drag_origin
            if delta.manhattanLength() > 5:
                new_pos = self.pos() + delta
                bounds = self.parentWidget().rect()
                x = max(4, min(new_pos.x(), bounds.width() - self.width() - 4))
                y = max(4, min(new_pos.y(), bounds.height() - self.height() - 4))
                self.move(x, y)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_origin = None
        super().mouseReleaseEvent(event)


class NotificationCenter(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("MB Notifications")
        self.resize(390, 330)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<h2>Notifications</h2>"))
        self.items = QListWidget()
        self.items.addItem("MB OS is running.")
        layout.addWidget(self.items)
        clear = QPushButton("Clear notifications")
        clear.clicked.connect(self.items.clear)
        layout.addWidget(clear)


class Desktop(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MB OS")
        self.resize(1180, 760)
        self.setMinimumSize(800, 550)
        self.setStyleSheet("QMainWindow { background:#101827; }")
        self._windows = {}
        self._animations = []
        self.settings = QSettings("MadeByManav", "MB-OS")
        self.notifications = NotificationCenter(self)
        self._build_shell()
        self._build_tray()
        self._apply_wallpaper()
        self.status_timer = QTimer(self)
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(15000)
        self.update_status()

    def _build_shell(self):
        shell = QWidget()
        shell.setObjectName("desktopShell")
        shell.setStyleSheet(
            "QWidget#desktopShell { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            "stop:0 #101522,stop:0.48 #1a3150,stop:1 #101a2b); }"
        )
        outer = QVBoxLayout(shell)
        outer.setContentsMargins(16, 13, 16, 10)
        outer.setSpacing(9)

        top = QHBoxLayout()
        brand = QLabel("MB")
        brand.setFont(QFont("Noto Sans", 23, QFont.Bold))
        brand.setStyleSheet("color:#8fc5ff;")
        top.addWidget(brand)
        top.addWidget(QLabel("MADE BY MANAV  /  DESKTOP"))
        top.addStretch()
        self.status_label = QLabel("Checking system…")
        top.addWidget(self.status_label)
        self.clock = QLabel()
        top.addWidget(self.clock)
        outer.addLayout(top)

        self.mdi = QMdiArea()
        self.mdi.setViewMode(QMdiArea.SubWindowView)
        self.mdi.setStyleSheet(
            "QMdiArea { background:transparent; border:none; } "
            "QMdiSubWindow { background:#172337; border:1px solid #526b8a; }"
        )
        outer.addWidget(self.mdi, 1)
        self._add_desktop_icons()

        taskbar = QFrame()
        taskbar.setObjectName("taskbar")
        taskbar.setStyleSheet(
            "QFrame#taskbar { background:#0c1421; border:1px solid #344861; border-radius:13px; }"
        )
        bar = QHBoxLayout(taskbar)
        bar.setContentsMargins(8, 6, 8, 6)
        self.launcher_button = QPushButton("✦  MB")
        self.launcher_button.clicked.connect(self.show_launcher)
        bar.addWidget(self.launcher_button)
        for title, callback in [
            ("▤ Files", self.open_files),
            (">_ Terminal", self.open_terminal),
            ("⚙ Settings", self.open_settings),
        ]:
            button = QPushButton(title)
            button.clicked.connect(callback)
            bar.addWidget(button)

        self.window_buttons = QWidget()
        self.window_buttons_layout = QHBoxLayout(self.window_buttons)
        self.window_buttons_layout.setContentsMargins(0, 0, 0, 0)
        bar.addWidget(self.window_buttons, 1)

        self.notifications_button = QPushButton("♧")
        self.notifications_button.setToolTip("Open notification center")
        self.notifications_button.clicked.connect(self.show_notifications)
        bar.addWidget(self.notifications_button)
        bar.addWidget(QLabel("MB OS"))
        outer.addWidget(taskbar)

        self.setCentralWidget(shell)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_clock)
        self.timer.start(1000)
        self.update_clock()
        self.mdi.subWindowActivated.connect(self.refresh_taskbar)

    def _add_desktop_icons(self):
        viewport = self.mdi.viewport()
        self.desktop_icons = [
            DesktopIcon("▤\nFiles", self.open_files, viewport),
            DesktopIcon(">_\nTerminal", self.open_terminal, viewport),
            DesktopIcon("⚙\nSettings", self.open_settings, viewport),
            DesktopIcon("ⓘ\nAbout MB", self.open_about, viewport),
        ]
        for index, icon in enumerate(self.desktop_icons):
            icon.move(14, 14 + index * 82)
            icon.show()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "desktop_icons"):
            for icon in self.desktop_icons:
                bounds = self.mdi.viewport().rect()
                icon.move(min(icon.x(), max(4, bounds.width() - icon.width() - 4)),
                          min(icon.y(), max(4, bounds.height() - icon.height() - 4)))

    def update_clock(self):
        self.clock.setText(QDateTime.currentDateTime().toString("ddd, MMM d  •  h:mm AP"))

    def update_status(self):
        parts = []
        try:
            result = subprocess.run(
                ["nmcli", "-t", "-f", "NAME", "connection", "show", "--active"],
                capture_output=True, text=True, timeout=2, check=False
            )
            if result.returncode == 0 and result.stdout.strip():
                parts.append("Wi-Fi: connected")
            else:
                parts.append("Network: offline")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            parts.append("Network: n/a")
        battery = Path("/sys/class/power_supply")
        found_battery = False
        if battery.exists():
            for item in battery.glob("*/capacity"):
                try:
                    parts.append(f"Battery: {item.read_text().strip()}%")
                    found_battery = True
                    break
                except OSError:
                    pass
        if not found_battery:
            parts.append("Battery: n/a")
        try:
            audio = subprocess.run(
                ["amixer", "get", "Master"], capture_output=True, text=True,
                timeout=2, check=False
            )
            import re
            match = re.search(r"\[(\d{1,3})%\]", audio.stdout)
            parts.append(f"Volume: {match.group(1)}%" if match else "Volume: n/a")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            parts.append("Volume: n/a")
        self.status_label.setText("  •  ".join(parts))

    def change_volume(self, command):
        try:
            result = subprocess.run(
                ["amixer", "sset", "Master", command],
                capture_output=True, text=True, timeout=2, check=False
            )
            if result.returncode == 0:
                self.update_status()
            else:
                self.notify("Sound", "No compatible ALSA Master control was found.")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self.notify("Sound", "Install or configure ALSA amixer to control volume.")

    def _build_tray(self):
        self.tray = None
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self.tray = QSystemTrayIcon(self)
        self.tray.setToolTip("MB OS")
        menu = QMenu()
        for label, callback in [
            ("Open MB Files", self.open_files),
            ("Open MB Terminal", self.open_terminal),
            ("Notifications", self.show_notifications),
        ]:
            action = QAction(label, self)
            action.triggered.connect(callback)
            menu.addAction(action)
        sound_menu = menu.addMenu("Volume")
        for label, command in [
            ("Volume up", "5%+"),
            ("Volume down", "5%-"),
            ("Mute / unmute", "toggle"),
        ]:
            sound_action = QAction(label, self)
            sound_action.triggered.connect(
                lambda checked=False, value=command: self.change_volume(value)
            )
            sound_menu.addAction(sound_action)
        menu.addSeparator()
        exit_action = QAction("Exit MB OS", self)
        exit_action.triggered.connect(self.close)
        menu.addAction(exit_action)
        self.tray.setContextMenu(menu)
        self.tray.show()

    def notify(self, title, message):
        self.notifications.items.addItem(f"{title}: {message}")
        if self.tray:
            self.tray.showMessage(title, message, QSystemTrayIcon.Information, 3000)

    def show_notifications(self):
        self.notifications.show()
        self.notifications.raise_()
        self.notifications.activateWindow()

    def show_launcher(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("MB App Launcher")
        dialog.resize(390, 430)
        dialog.setStyleSheet(APP_STYLE + "QDialog { background:#152238; }")
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel("<h2>MB App Launcher</h2>"))
        search = QLineEdit()
        search.setPlaceholderText("Search apps…")
        layout.addWidget(search)
        apps = QListWidget()
        names = ["MB Files", "MB Terminal", "MB Settings", "About MB OS"]
        apps.addItems(names)
        layout.addWidget(apps)
        actions = {
            "MB Files": self.open_files,
            "MB Terminal": self.open_terminal,
            "MB Settings": self.open_settings,
            "About MB OS": self.open_about,
        }
        apps.itemDoubleClicked.connect(lambda item: (dialog.accept(), actions[item.text()]()))
        search.textChanged.connect(
            lambda value: [apps.item(i).setHidden(value.lower() not in apps.item(i).text().lower())
                           for i in range(apps.count())]
        )
        buttons = QHBoxLayout()
        wallpaper = QPushButton("Change wallpaper")
        wallpaper.clicked.connect(self.choose_wallpaper)
        buttons.addWidget(wallpaper)
        close_button = QPushButton("Close")
        close_button.clicked.connect(dialog.accept)
        buttons.addWidget(close_button)
        layout.addLayout(buttons)
        dialog.exec()

    def choose_wallpaper(self):
        filename, _ = QFileDialog.getOpenFileName(
            self, "Choose desktop wallpaper", str(Path.home()),
            "Images (*.png *.jpg *.jpeg *.bmp *.webp)"
        )
        if filename:
            self.settings.setValue("wallpaper", filename)
            self._apply_wallpaper()
            self.notify("Appearance", "Desktop wallpaper updated.")

    def _apply_wallpaper(self):
        path = self.settings.value("wallpaper", "", type=str)
        if path and Path(path).is_file():
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                self.mdi.setBackground(pixmap.scaled(
                    self.mdi.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation
                ))
                return
        self.mdi.setBackground(Qt.transparent)

    def _open_app(self, key, title, factory, size):
        old = self._windows.get(key)
        if old is not None:
            try:
                if old.isMinimized():
                    old.showNormal()
                self.mdi.setActiveSubWindow(old)
                old.raise_()
                return
            except RuntimeError:
                self._windows.pop(key, None)
        sub = QMdiSubWindow()
        sub.setAttribute(Qt.WA_DeleteOnClose, True)
        widget = factory()
        widget.setStyleSheet(APP_STYLE)
        sub.setWidget(widget)
        sub.setWindowTitle(title)
        sub.resize(*size)
        self.mdi.addSubWindow(sub)
        self._windows[key] = sub
        sub.destroyed.connect(lambda *_: self._remove_window(key))
        sub.show()
        self.mdi.setActiveSubWindow(sub)
        self._animate_window(sub)
        self.refresh_taskbar()

    def _animate_window(self, window):
        effect = QGraphicsOpacityEffect(window)
        window.setGraphicsEffect(effect)
        animation = QPropertyAnimation(effect, b"opacity", self)
        animation.setDuration(150)
        animation.setStartValue(0.25)
        animation.setEndValue(1.0)
        animation.finished.connect(lambda: self._animations.remove(animation) if animation in self._animations else None)
        self._animations.append(animation)
        animation.start()

    def _remove_window(self, key):
        self._windows.pop(key, None)
        self.refresh_taskbar()

    def refresh_taskbar(self, *_):
        while self.window_buttons_layout.count():
            item = self.window_buttons_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for key, window in list(self._windows.items()):
            try:
                if window.isVisible():
                    button = QPushButton(window.windowTitle())
                    button.setMaximumWidth(150)
                    button.clicked.connect(lambda checked=False, w=window: self.activate_window(w))
                    self.window_buttons_layout.addWidget(button)
            except RuntimeError:
                self._windows.pop(key, None)

    def activate_window(self, window):
        if window.isMinimized():
            window.showNormal()
        self.mdi.setActiveSubWindow(window)
        window.raise_()
        self.refresh_taskbar()

    def open_files(self):
        self._open_app("files", "MB Files", FilesApp, (760, 520))

    def open_terminal(self):
        self._open_app("terminal", "MB Terminal", TerminalApp, (760, 490))

    def open_settings(self):
        self._open_app("settings", "MB Settings", SettingsApp, (670, 500))

    def open_about(self):
        self._open_app("about", "About MB OS", AboutApp, (490, 350))

    def closeEvent(self, event):
        if self.tray:
            self.tray.hide()
        super().closeEvent(event)
