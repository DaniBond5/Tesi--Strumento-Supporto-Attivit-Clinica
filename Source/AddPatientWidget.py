from PyQt6.QtWidgets import QWidget, QGridLayout, QVBoxLayout, QPushButton, QSpinBox, QDoubleSpinBox, QLabel, QComboBox
import MainWindow

class AddPatientWidget(QWidget):
    
    def __init__(self, parent : MainWindow):
        QWidget.__init__(self, parent)
        self.parent = parent
        self.setup()

    def setup(self):
        mainLayout = QVBoxLayout()

        self.inputLayoutSetup()
        mainLayout.addLayout(self.inputLayout)
        
        addPatientButton = QPushButton("Aggiungi Paziente")
        addPatientButton.clicked.connect(self.addButtonClicked)
        mainLayout.addWidget(addPatientButton)
        
        self.setLayout(mainLayout)

    def inputLayoutSetup(self):
        self.inputLayout = QGridLayout()

        self.ageSBox = QSpinBox(self.parent)
        self.ageSBox.setRange(65, 120)

        self.inputLayout.addWidget(QLabel("Inserire età [65-120]"), 0, 0)
        self.inputLayout.addWidget(self.ageSBox, 1, 0)

        self.iadlSBox = QSpinBox(self.parent)
        self.iadlSBox.setRange(0, 14)

        self.inputLayout.addWidget(QLabel("Inserire IADL [0-14]"), 0, 1)
        self.inputLayout.addWidget(self.iadlSBox, 1, 1)

        self.barthelSBox = QSpinBox(self.parent)
        self.barthelSBox.setRange(0, 100)

        self.inputLayout.addWidget(QLabel("Inserire Barthel [0-100]"), 0, 2)
        self.inputLayout.addWidget(self.barthelSBox, 1, 2)

        self.tinettiSBox = QSpinBox(self.parent)
        self.tinettiSBox.setRange(0, 30)

        self.inputLayout.addWidget(QLabel("Inserire Tinetti [0-30]"), 0, 3)
        self.inputLayout.addWidget(self.tinettiSBox, 1, 3)
        
        self.mmseSBox = QDoubleSpinBox(self.parent)
        self.mmseSBox.setRange(0, 30)
        
        self.inputLayout.addWidget(QLabel("Inserire MMSE [0-30]"), 0, 4)
        self.inputLayout.addWidget(self.mmseSBox, 1, 4)

        self.sexBox = QComboBox()
        self.sexBox.addItems(["M", "F"])
        self.sexBox.setCurrentIndex(0)

        self.inputLayout.addWidget(QLabel("Inserire Sesso Del Paziente [M-F]"), 0, 5)
        self.inputLayout.addWidget(self.sexBox, 1, 5)
    
    def addButtonClicked(self):
        if not self.parent.dfModel.state.isEmpty():
            try:
                dati = {
                    "ETA\'" : self.ageSBox.value(),
                    "IADL/14" : self.iadlSBox.value(),
                    "BARTHEL" : self.barthelSBox.value(),
                    "TINETTI" : self.tinettiSBox.value(),
                    "MMSE" : self.mmseSBox.value(),
                    "SESSO" : self.sexBox.currentText(),
                    }
                success = self.parent.dfModel.addPatient(dati)
                if success:
                    self.parent.showConfirmMessage("Aggiunta avvenuta con successo!")
                else:
                    self.parent.showErrorMessage("C'è stato un errore durante l'aggiunta.")
            except Exception as e:
                self.parent.showErrorMessage(repr(e))
        else:
            self.parent.showErrorMessage("Non sono stati caricati dati! Leggere un file Excel prima di riprovare!")
