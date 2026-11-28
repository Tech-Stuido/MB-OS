import platform
from PySide6.QtWidgets import QWidget,QVBoxLayout,QLabel,QComboBox,QGroupBox,QFormLayout

class SettingsApp(QWidget):
    def __init__(self):
        super().__init__(); layout=QVBoxLayout(self)
        layout.addWidget(QLabel("<h2>MB Settings</h2>"))
        appearance=QGroupBox("Appearance"); form=QFormLayout(appearance)
        theme=QComboBox(); theme.addItems(["Midnight Blue","Dark Graphite"])
        form.addRow("Theme",theme); layout.addWidget(appearance)
        system=QGroupBox("System information"); info=QFormLayout(system)
        for label,value in [("Operating system",platform.platform()),("Python",platform.python_version()),("Architecture",platform.machine()),("Device",platform.node())]:
            info.addRow(label,QLabel(value))
        layout.addWidget(system); layout.addStretch()
