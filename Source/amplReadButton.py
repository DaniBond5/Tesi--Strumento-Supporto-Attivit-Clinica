from pathlib import Path
import json
from PyQt6.QtWidgets import QPushButton, QFileDialog
import MainWindow

class amplReadButton(QPushButton):

    def __init__(self, parent : MainWindow):
        QPushButton.__init__(self, parent)
        self.setText("Seleziona Cartella Installazione di AMPL")
        self.parent = parent
        self.clicked.connect(self.select)

    def select(self):
        try:
            home_dir = str(Path.home())
            file_path = QFileDialog.getExistingDirectory(self.parent, "Scegli Cartella Installazione AMPL", home_dir)
            if file_path:
                data = {
                    "AMPL" : file_path
                }
                jsonStr = json.dumps(data)
                with open("installazione-ampl.json", "w") as f:
                    f.write(jsonStr)

                self.parent.amplLabel.setText("Installazione AMPL caricata: "+ file_path)
                self.parent.dfModel.state.acquireAMPLInstallation(file_path)
                self.parent.showConfirmMessage("Installazione AMPL selezionata!")
            else: 
                self.parent.showErrorMessage("Nessuna cartella selezionata!")
        except Exception as e:
            self.parent.showErrorMessage(repr(e))