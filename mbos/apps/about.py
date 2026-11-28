from PySide6.QtWidgets import QWidget,QVBoxLayout,QLabel
from mbos import __version__

class AboutApp(QWidget):
    def __init__(self):
        super().__init__(); layout=QVBoxLayout(self)
        title=QLabel("<h1>MB OS</h1>"); title.setStyleSheet("color:#80baff;")
        layout.addWidget(title); layout.addWidget(QLabel("Made By Manav"))
        layout.addWidget(QLabel(f"Version: {__version__}"))
        layout.addWidget(QLabel("Python desktop environment for Raspberry Pi OS."))
        layout.addStretch()
