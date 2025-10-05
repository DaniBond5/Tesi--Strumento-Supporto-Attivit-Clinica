from pathlib import Path
from PyQt6.QtWidgets import QPushButton, QFileDialog
import pandas as pd
import MainWindow

class ExportButton(QPushButton):

    def __init__(self, parent : MainWindow):
        QPushButton.__init__(self, parent)
        self.setText("Esporta Dati")
        self.parent = parent
        self.clicked.connect(self.export)

    def export(self):
        if not self.parent.dfModel.state.isEmpty():
            try:
                home_dir = str(Path.home())
                dir = QFileDialog.getExistingDirectory(self.parent, "Scegli Cartella", home_dir)
                if not dir:
                    return
                with pd.ExcelWriter(path = dir+'/''output.xlsx', engine="openpyxl") as writer:
                        self.parent.dfModel.state.getDataFrame().to_excel(writer, sheet_name="Dati", index=False)
                self.parent.showConfirmMessage("File Excel salvato con successo!")
            except Exception as e:
                self.parent.showErrorMessage(repr(e))
        else:
            self.parent.showErrorMessage("Non è stato caricato un insieme di dati! Leggere un file prima di riprovare")