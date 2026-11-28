import subprocess
from pathlib import Path
from PySide6.QtWidgets import QWidget,QVBoxLayout,QPlainTextEdit,QLineEdit,QLabel

class TerminalApp(QWidget):
    def __init__(self):
        super().__init__(); self.cwd=Path.home()
        layout=QVBoxLayout(self)
        layout.addWidget(QLabel("MB Terminal — commands run as your logged-in Linux user"))
        self.output=QPlainTextEdit(); self.output.setReadOnly(True)
        self.output.setStyleSheet("background:#090e16;color:#c8f7d2;font-family:monospace;")
        self.command=QLineEdit(); self.command.setPlaceholderText("Type a command and press Enter")
        self.command.returnPressed.connect(self.run_command)
        layout.addWidget(self.output,1); layout.addWidget(self.command)
        self.write("MB Terminal ready. Type help for built-in commands.")
    def write(self,text): self.output.appendPlainText(text.rstrip())
    def run_command(self):
        command=self.command.text().strip(); self.command.clear()
        if not command:return
        if command=="help": self.write("Built-ins: help, pwd, clear. Other commands run in bash."); return
        if command=="clear": self.output.clear(); return
        if command=="pwd": self.write(str(self.cwd)); return
        try:
            result=subprocess.run(["/bin/bash","-lc",command],cwd=self.cwd,capture_output=True,text=True,timeout=20)
            self.write("$ "+command)
            if result.stdout:self.write(result.stdout)
            if result.stderr:self.write(result.stderr)
            if result.returncode:self.write(f"[exit code {result.returncode}]")
        except subprocess.TimeoutExpired:self.write("Command timed out after 20 seconds.")
        except Exception as exc:self.write(f"Error: {exc}")
