from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QListWidget,QListWidgetItem,QMessageBox

class FilesApp(QWidget):
    def __init__(self):
        super().__init__()
        self.current=Path.home()
        layout=QVBoxLayout(self)
        bar=QHBoxLayout()
        self.path_label=QLabel()
        self.path_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        for label,fn in [("Home",self.go_home),("↑ Up",self.go_up),("↻ Refresh",self.refresh)]:
            button=QPushButton(label); button.clicked.connect(fn); bar.addWidget(button)
        bar.insertWidget(0,self.path_label,1)
        layout.addLayout(bar)
        self.listing=QListWidget(); self.listing.itemDoubleClicked.connect(self.open_item); layout.addWidget(self.listing,1)
        self.status=QLabel(); layout.addWidget(self.status)
        self.refresh()
    def go_home(self): self.current=Path.home(); self.refresh()
    def go_up(self):
        if self.current.parent!=self.current: self.current=self.current.parent
        self.refresh()
    def refresh(self):
        self.path_label.setText(str(self.current)); self.listing.clear()
        try:
            entries=sorted(self.current.iterdir(),key=lambda p:(not p.is_dir(),p.name.casefold()))
            for entry in entries:
                item=QListWidgetItem(("▣  " if entry.is_dir() else "·  ")+entry.name)
                item.setData(Qt.UserRole,str(entry)); self.listing.addItem(item)
            self.status.setText(f"{len(entries)} items")
        except (PermissionError,OSError) as exc: self.status.setText(f"Cannot read folder: {exc}")
    def open_item(self,item):
        target=Path(item.data(Qt.UserRole))
        if target.is_dir(): self.current=target; self.refresh()
        else: QMessageBox.information(self,"MB Files",f"Selected file:\n{target}\n\nFile preview is planned for a later release.")
