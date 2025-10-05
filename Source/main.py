import MainWindow
import sys, os
from PyQt6.QtWidgets import QApplication

basedir = os.path.dirname(__file__)
app = QApplication(sys.argv)
window = MainWindow.MainWindow()
window.show()
with open(os.path.join(basedir, "style.qss"), "r") as f:
        _style = f.read()
        app.setStyleSheet(_style)
sys.exit(app.exec())