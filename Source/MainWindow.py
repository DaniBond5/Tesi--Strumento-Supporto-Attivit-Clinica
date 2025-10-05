from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QLabel, QMessageBox, QVBoxLayout, QPushButton
import json
import pandas as pd
import ReadButton, ExportButton, AddPatientWidget, DataFrameTableWidget, DataFrameTableModel, GraphsWindow, CriticalPatientsWindow, amplReadButton

class MainWindow(QMainWindow):
    dfModel = DataFrameTableModel.DataFrameTableModel()
    loaded = False
    firstLoad = False

    def __init__(self):
        super().__init__()
        self.uiSetup()

    def uiSetup(self):
        self.setWindowTitle("Applicazione")
        self.setMinimumSize(1000, 800)

        self.mainLayout = QVBoxLayout()

        self.fileLabel = QLabel()
        try:
            with open("ultimo-file-letto.json", "r") as f:
                lastReadFilePath = json.load(f)
                df = pd.read_excel(pd.ExcelFile(lastReadFilePath["ULTIMOFILE"]))
                self.fileLabel.setText("File caricato: " + lastReadFilePath["ULTIMOFILE"])
                self.firstLoad = True
                self.loaded = True
        except FileNotFoundError:
            self.fileLabel.setText("Nessun file caricato")

        self.amplLabel = QLabel()
        try:
            with open("installazione-ampl.json", "r") as f:
                installazione = json.load(f)
                self.dfModel.state.acquireAMPLInstallation(installazione["AMPL"])
                self.amplLabel.setText("Installazione AMPL caricata: " + self.dfModel.state.getAMPLInstallation())
        except FileNotFoundError:
            self.amplLabel.setText("Installazione AMPL non caricata!")

        topLayout = QVBoxLayout()

        fileLayout = QHBoxLayout()
        fileLayout.addWidget(self.fileLabel)
        fileLayout.addWidget(ReadButton.ReadButton(self))
        fileLayout.addWidget(ExportButton.ExportButton(self))

        topLayout.addLayout(fileLayout)

        amplLayout = QHBoxLayout()
        amplLayout.addWidget(self.amplLabel)
        amplLayout.addWidget(amplReadButton.amplReadButton(self))
        
        topLayout.addLayout(amplLayout)

        self.addPatientWidget = AddPatientWidget.AddPatientWidget(self)
        if self.dfModel.state.isEmpty():
            self.addPatientWidget.setEnabled(False)            
    
        graphsWindowButton = QPushButton("Vedi Grafici")
        graphsWindowButton.clicked.connect(self.openGraphsWindow)

        criticalPatientsWindowButton = QPushButton("Finestra Pazienti Critici")
        criticalPatientsWindowButton.clicked.connect(self.openCriticalWindow)

        self.mainLayout.addLayout(topLayout)
        self.mainLayout.addWidget(graphsWindowButton)
        self.mainLayout.addWidget(criticalPatientsWindowButton)
        self.mainLayout.addWidget(self.addPatientWidget)

        self.mainWidget = QWidget()
        self.mainWidget.setLayout(self.mainLayout)
        
        if self.firstLoad:
            self.readData(lastReadFilePath["ULTIMOFILE"], df)
            self.firstLoad = False

        self.setCentralWidget(self.mainWidget)

    def openGraphsWindow(self):
        if self.dfModel.state.isEmpty():
            self.showErrorMessage("Caricare un file prima di accedere ai grafici!")
        else:
            self.graphsWindow = GraphsWindow.GraphsWindow(self.dfModel.state)
            self.graphsWindow.show()

    def openCriticalWindow(self):
        if self.dfModel.state.isEmpty():
            self.showErrorMessage("Caricare un file prima di accedere a questa finestra!")
        else:
            self.criticalWindow = CriticalPatientsWindow.CriticalPatientsWindow(self.dfModel)
            self.criticalWindow.show()

    def readData(self, file, df):
        self.dfModel.state.acquireData(file, df)
        if not self.loaded or self.firstLoad:
            self.table = DataFrameTableWidget.DataFrameTableWidget(self, self.dfModel)
            self.mainLayout.addWidget(self.table)
            self.mainWidget.setLayout(self.mainLayout)
            self.addPatientWidget.setEnabled(True)
            self.loaded = True
        else:
            self.mainLayout.removeWidget(self.table)
            self.table = DataFrameTableWidget.DataFrameTableWidget(self, self.dfModel)
            self.mainLayout.addWidget(self.table)
            self.mainWidget.setLayout(self.mainLayout)

    def showConfirmMessage(self, text):
        msg = QMessageBox(self)
        msg.setWindowTitle("Successo!")
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setText(text)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()

    def showErrorMessage(self, text):
        msg = QMessageBox(self)
        msg.setWindowTitle("Attenzione")
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setText(text)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()
    