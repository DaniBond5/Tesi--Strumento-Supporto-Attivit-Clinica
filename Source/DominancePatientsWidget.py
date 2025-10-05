from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel
import DominatingGFinder, NonDominatedSFinder

class DominancePatientsWidget(QWidget):

    def __init__(self, parent : QWidget):
        super().__init__(parent)
        self.parent = parent
        self.setup()

    def setup(self):
        dominanceLayout = QVBoxLayout()
        
        findDominatorsButton = QPushButton("Evidenzia Pazienti Gravi Dominanti")
        findDominatorsButton.clicked.connect(self.highlightDominatingG)
        dominanceLayout.addWidget(findDominatorsButton)

        self.dominatingLabel = QLabel(f"Pazienti Gravi dominanti:\n")
        dominanceLayout.addWidget(self.dominatingLabel)

        findNonDominatedButton = QPushButton("Evidenzia Pazienti Severi Non Dominati")
        findNonDominatedButton.clicked.connect(self.highlightNonDominatedS)
        dominanceLayout.addWidget(findNonDominatedButton)

        self.nonDominatedLabel = QLabel("Pazienti Severi non dominati:\n")
        dominanceLayout.addWidget(self.nonDominatedLabel)

        self.setLayout(dominanceLayout)

    def highlightDominatingG(self):
        if not self.parent.model.state.getAMPLInstallation():
            self.parent.showErrorMessage("Non è stata selezionata un'installazione AMPL, funzione non disponibile!")
            return

        GFinder = DominatingGFinder.DominatingGFinder(self.parent.model.state, self.parent.graveModel.genderFilter)
        idDominanti = GFinder.findDominatingGPatients()
        self.parent.highlightPatients(idDominanti)
        self.updateDominatingLabel(idDominanti)

    def updateDominatingLabel(self, ids):
        text = f"Pazienti Gravi dominanti:\n"
        for i in range(0, len(ids)):
            text += f"{ids[i] + 1}"
            if i != len(ids) - 1:
                text += ", "
        self.dominatingLabel.setText(text)

    def highlightNonDominatedS(self):
        if not self.parent.model.state.getAMPLInstallation():
            self.parent.showErrorMessage("Non è stata selezionata un'installazione AMPL, funzione non disponibile!")
            return

        SFinder = NonDominatedSFinder.NonDominatedSFinder(self.parent.model.state, self.parent.severeModel.genderFilter)
        idNonDominati = SFinder.findNonDominatedSPatients()
        self.parent.highlightPatients(idNonDominati)
        self.updateNonDominatedLabel(idNonDominati)

    def updateNonDominatedLabel(self, ids):
        text = f"Pazienti Severi non dominati:\n"
        for i in range(0, len(ids)):
            text += f"{ids[i] + 1}"
            if i!= len(ids) - 1:
                text += ", "
        self.nonDominatedLabel.setText(text)