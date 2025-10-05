from PyQt6.QtWidgets import QMainWindow, QTableView, QVBoxLayout, QLabel, QWidget, QHBoxLayout, QPushButton, QMessageBox
import DataFrameTableModel, SeverityFilterModel, DominancePatientsWidget, InconsistentPairsWidget, ThresholdWidget

class CriticalPatientsWindow(QMainWindow):

    def __init__(self, model : DataFrameTableModel):
        super().__init__()
        self.model = model
        self.msg = QMessageBox(self)
        self.uiSetup()

    def uiSetup(self):
        self.setWindowTitle("Identificazione Pazienti Critici")
        self.setMinimumSize(1000, 800)

        mainLayout = QVBoxLayout()

        thresholdWidget = ThresholdWidget.ThresholdWidget(self)
        mainLayout.addWidget(thresholdWidget)

        filterLayout = QHBoxLayout()

        onlyMaleButton = QPushButton("Mostra Solo Maschi")
        onlyMaleButton.clicked.connect(lambda : self.setGenderFilter("M"))
        filterLayout.addWidget(onlyMaleButton)

        onlyFemaleButton = QPushButton("Mostra Solo Femmine")
        onlyFemaleButton.clicked.connect(lambda : self.setGenderFilter("F"))
        filterLayout.addWidget(onlyFemaleButton)

        everyoneButton = QPushButton("Mostra Tutti I Pazienti")
        everyoneButton.clicked.connect(lambda : self.setGenderFilter(None))
        filterLayout.addWidget(everyoneButton)

        mainLayout.addLayout(filterLayout)

        changesLayout = QHBoxLayout()

        saveButton = QPushButton("Salva Modifiche")
        saveButton.clicked.connect(self.applySaves)
        changesLayout.addWidget(saveButton)

        revertButton = QPushButton("Annulla Tutte Le Modifiche")
        revertButton.clicked.connect(self.resetChanges)
        changesLayout.addWidget(revertButton)

        undoButton = QPushButton("Annulla Ultima Modifica")
        undoButton.clicked.connect(self.model.undoLatestChange)
        changesLayout.addWidget(undoButton)

        redoButton = QPushButton("Ripeti Ultima Modifica Annullata")
        redoButton.clicked.connect(self.model.redoLatestUndoneChange)
        changesLayout.addWidget(redoButton)

        mainLayout.addLayout(changesLayout)

        tablesLayout = QHBoxLayout()

        severeTableLayout = QVBoxLayout()
        self.severeModel = SeverityFilterModel.SeverityFilterModel(severity=True)
        self.severeModel.setSourceModel(self.model)
        self.severeView = QTableView()
        self.severeView.setModel(self.severeModel)
        self.severeView.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.severeView.setSelectionMode(QTableView.SelectionMode.SingleSelection)
        severeTableLayout.addWidget(QLabel("Pazienti Severi"))
        severeTableLayout.addWidget(self.severeView)
        
        graveTableLayout = QVBoxLayout()
        self.graveModel = SeverityFilterModel.SeverityFilterModel(severity=False)
        self.graveModel.setSourceModel(self.model)
        self.graveView = QTableView()
        self.graveView.setModel(self.graveModel)
        self.graveView.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.graveView.setSelectionMode(QTableView.SelectionMode.SingleSelection)
        graveTableLayout.addWidget(QLabel("Pazienti Gravi"))
        graveTableLayout.addWidget(self.graveView)

        tablesLayout.addLayout(severeTableLayout)
        tablesLayout.addLayout(graveTableLayout)

        mainLayout.addLayout(tablesLayout)

        criticalPatientsLayout = QHBoxLayout()

        dominanceWidget = DominancePatientsWidget.DominancePatientsWidget(self)
        criticalPatientsLayout.addWidget(dominanceWidget)

        inconsistentPairsWidget = InconsistentPairsWidget.InconsistentPairsWidget(self)
        criticalPatientsLayout.addWidget(inconsistentPairsWidget)

        mainLayout.addLayout(criticalPatientsLayout)

        widget = QWidget()
        widget.setLayout(mainLayout)
        self.setCentralWidget(widget)
        self.show()

    def showConfirmMessage(self, text):
        self.msg.setWindowTitle("Successo!")
        self.msg.setIcon(QMessageBox.Icon.Information)
        self.msg.setText(text)
        self.msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        self.msg.exec()

    def showErrorMessage(self, text):
        self.msg.setWindowTitle("Errore!")
        self.msg.setIcon(QMessageBox.Icon.Warning)
        self.msg.setText(text)
        self.msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        self.msg.exec()

    def applySaves(self):
        success = self.model.state.applyChanges()
        if success:
            self.showConfirmMessage("Salvataggio avvenuto con successo!")
        else:
            self.showErrorMessage("Si è verificato un errore durante il salvataggio!")

    def resetChanges(self):
        self.model.resetModel()
        self.showConfirmMessage("Tutte le modifiche sono state annullate!")

    def highlightPatients(self, patients):
        self.severeModel.highlightRows(patients)
        self.graveModel.highlightRows(patients)

    def setGenderFilter(self, filter : str | None):
        self.severeModel.clearHighlightedRows()
        self.severeModel.setGenderFilter(filter)
        self.graveModel.clearHighlightedRows()
        self.graveModel.setGenderFilter(filter)

    def clearHighlightedCells(self):
        self.severeModel.clearHighlightedCells()
        self.graveModel.clearHighlightedCells()

    def highlightCells(self, cells : dict):
        self.graveModel.highlightCells(cells)
        self.severeModel.highlightCells(cells)
