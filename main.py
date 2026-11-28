"""Launch the MB OS desktop shell."""
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont
from mbos.desktop import Desktop

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("MB OS")
    app.setOrganizationName("Made By Manav")
    app.setFont(QFont("Noto Sans", 10))
    desktop = Desktop()
    desktop.show()
    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())
