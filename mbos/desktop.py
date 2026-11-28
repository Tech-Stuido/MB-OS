from PySide6.QtCore import Qt, QTimer, QDateTime
from PySide6.QtGui import QFont, QAction
from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QMenu, QMdiArea, QMdiSubWindow
from mbos.apps.files import FilesApp
from mbos.apps.settings import SettingsApp
from mbos.apps.terminal import TerminalApp
from mbos.apps.about import AboutApp

APP_STYLE = """
QWidget { color:#edf3fc; }
QPushButton { background:#25344b; color:#f4f7fc; border:1px solid #40536e; border-radius:9px; padding:9px 13px; }
QPushButton:hover { background:#354b69; }
QMenu { background:#1b2638; color:white; border:1px solid #40536e; }
QMenu::item { padding:8px 28px 8px 12px; }
QMenu::item:selected { background:#354b68; }
QLineEdit,QListWidget,QPlainTextEdit { background:#0d1420; color:#eaf1fb; border:1px solid #35445c; border-radius:7px; padding:7px; }
QGroupBox { border:1px solid #40516a; border-radius:9px; margin-top:12px; padding:12px; }
"""

class Desktop(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MB OS")
        self.resize(1180, 760)
        self.setMinimumSize(800, 550)
        self.setStyleSheet("QMainWindow { background:#101827; }")
        self._windows = {}
        shell = QWidget()
        shell.setObjectName("desktopShell")
        shell.setStyleSheet("""QWidget#desktopShell { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #101522,stop:0.48 #1a3150,stop:1 #101a2b); }""")
        outer = QVBoxLayout(shell)
        outer.setContentsMargins(16,13,16,10)
        outer.setSpacing(9)
        top = QHBoxLayout()
        brand = QLabel("MB")
        brand.setFont(QFont("Noto Sans",23,QFont.Bold))
        brand.setStyleSheet("color:#8fc5ff;")
        top.addWidget(brand)
        top.addWidget(QLabel("MADE BY MANAV  /  DESKTOP"))
        top.addStretch()
        self.clock = QLabel()
        top.addWidget(self.clock)
        outer.addLayout(top)
        self.mdi = QMdiArea()
        self.mdi.setViewMode(QMdiArea.SubWindowView)
        self.mdi.setStyleSheet("QMdiArea { background:transparent; border:none; } QMdiSubWindow { background:#172337; border:1px solid #526b8a; }")
        outer.addWidget(self.mdi,1)
        taskbar = QFrame()
        taskbar.setObjectName("taskbar")
        taskbar.setStyleSheet("QFrame#taskbar { background:#0c1421; border:1px solid #344861; border-radius:13px; }")
        bar = QHBoxLayout(taskbar)
        bar.setContentsMargins(8,6,8,6)
        self.launcher_button = QPushButton("✦  MB")
        self.launcher_button.clicked.connect(self.show_launcher)
        bar.addWidget(self.launcher_button)
        for title, callback in [("▤ Files",self.open_files),(">_ Terminal",self.open_terminal),("⚙ Settings",self.open_settings)]:
            button=QPushButton(title); button.clicked.connect(callback); bar.addWidget(button)
        self.window_buttons=QWidget()
        self.window_buttons_layout=QHBoxLayout(self.window_buttons)
        self.window_buttons_layout.setContentsMargins(0,0,0,0)
        bar.addWidget(self.window_buttons,1)
        bar.addWidget(QLabel("● Ready"))
        outer.addWidget(taskbar)
        self.setCentralWidget(shell)
        self.timer=QTimer(self); self.timer.timeout.connect(self.update_clock); self.timer.start(1000); self.update_clock()
        self.mdi.subWindowActivated.connect(self.refresh_taskbar)

    def update_clock(self):
        self.clock.setText(QDateTime.currentDateTime().toString("ddd, MMM d  •  h:mm AP"))

    def show_launcher(self):
        menu=QMenu(self); menu.setStyleSheet(APP_STYLE)
        for title, callback in [("MB Files",self.open_files),("MB Terminal",self.open_terminal),("MB Settings",self.open_settings),("About MB OS",self.open_about)]:
            action=QAction(title,self); action.triggered.connect(callback); menu.addAction(action)
        menu.addSeparator()
        quit_action=QAction("Exit MB OS",self); quit_action.triggered.connect(self.close); menu.addAction(quit_action)
        menu.exec(self.launcher_button.mapToGlobal(self.launcher_button.rect().bottomLeft()))

    def _open_app(self,key,title,factory,size):
        old=self._windows.get(key)
        if old is not None:
            try:
                if old.isMinimized(): old.showNormal()
                self.mdi.setActiveSubWindow(old); old.raise_(); return
            except RuntimeError: self._windows.pop(key,None)
        sub=QMdiSubWindow(); sub.setAttribute(Qt.WA_DeleteOnClose,True)
        widget=factory(); widget.setStyleSheet(APP_STYLE)
        sub.setWidget(widget); sub.setWindowTitle(title); sub.resize(*size)
        self.mdi.addSubWindow(sub); self._windows[key]=sub
        sub.destroyed.connect(lambda *_: self._remove_window(key))
        sub.show(); self.mdi.setActiveSubWindow(sub); self.refresh_taskbar()

    def _remove_window(self,key):
        self._windows.pop(key,None); self.refresh_taskbar()

    def refresh_taskbar(self,*_):
        while self.window_buttons_layout.count():
            item=self.window_buttons_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        for key,window in list(self._windows.items()):
            try:
                if window.isVisible():
                    button=QPushButton(window.windowTitle()); button.setMaximumWidth(150)
                    button.clicked.connect(lambda checked=False,w=window:self.activate_window(w))
                    self.window_buttons_layout.addWidget(button)
            except RuntimeError: self._windows.pop(key,None)

    def activate_window(self,window):
        if window.isMinimized(): window.showNormal()
        self.mdi.setActiveSubWindow(window); window.raise_(); self.refresh_taskbar()

    def open_files(self): self._open_app("files","MB Files",FilesApp,(760,520))
    def open_terminal(self): self._open_app("terminal","MB Terminal",TerminalApp,(760,490))
    def open_settings(self): self._open_app("settings","MB Settings",SettingsApp,(670,500))
    def open_about(self): self._open_app("about","About MB OS",AboutApp,(490,350))
