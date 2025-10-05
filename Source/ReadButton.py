from pathlib import Path
import json
from PyQt6.QtWidgets import QPushButton, QFileDialog
import pandas as pd
import MainWindow

class ReadButton(QPushButton):

    def __init__(self, parent : MainWindow):
        QPushButton.__init__(self, parent)
        self.setText("Leggi File")
        self.parent = parent
        self.clicked.connect(self.read)

    def read(self):
        try:
            home_dir = str(Path.home())
            file_path = QFileDialog.getOpenFileName(self.parent, "Scegli File Excel", home_dir)[0]
            if file_path:
                data = {
                    "ULTIMOFILE" : file_path
                }
                jsonStr = json.dumps(data)
                with open("ultimo-file-letto.json", "w") as f:
                    f.write(jsonStr)

                df = pd.read_excel(pd.ExcelFile(file_path))
                self.parent.readData(file_path, df)
                self.parent.fileLabel.setText("File caricato: " + file_path)
                self.parent.showConfirmMessage("File letto correttamente!")
            else: 
                self.parent.showErrorMessage("Nessun file selezionato!")
        except Exception as e:
            self.parent.showErrorMessage(repr(e))