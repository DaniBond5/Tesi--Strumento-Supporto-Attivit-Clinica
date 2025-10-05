from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel
import InconsistentPairsFinder

class InconsistentPairsWidget(QWidget):
    
    def __init__(self, parent : QWidget):
        super().__init__(parent)
        self.parent = parent
        self.setup()

    def setup(self):
        pairsLayout = QVBoxLayout()
        inconsistentPairsAgeButton = QPushButton("Evidenzia Coppie Inconsistenti Considerando L'età")
        inconsistentPairsAgeButton.clicked.connect(self.highlightInconsistentPatientsWithAge)
        pairsLayout.addWidget(inconsistentPairsAgeButton)

        self.pairsAgeLabel = QLabel(f"Coppie inconsistenti considerando l'età (Severo, Grave):\n")
        pairsLayout.addWidget(self.pairsAgeLabel)

        inconsistentPairsAgelessButton = QPushButton("Evidenzia Coppie Inconsistenti Ignorando L'età")
        inconsistentPairsAgelessButton.clicked.connect(self.highlightInconsistentePatientsAgeless)
        pairsLayout.addWidget(inconsistentPairsAgelessButton)

        self.pairsAgelessLabel = QLabel(f"Coppie inconsistenti ignorando l'età\n")
        pairsLayout.addWidget(self.pairsAgelessLabel)

        self.setLayout(pairsLayout)

    def highlightInconsistentPatientsWithAge(self):
        pairFinder = InconsistentPairsFinder.InconsistentPairsFinder(self.parent.model.state, self.parent.severeModel.genderFilter)

        inconsistentPatients = []        
        for elements in pairFinder.getInconsistentPairs5D():
            inconsistentPatients.append(elements[0])
            inconsistentPatients.append(elements[1])

        self.parent.highlightPatients(inconsistentPatients)
        self.updateInconsistentAgeLabel(inconsistentPatients)

    def updateInconsistentAgeLabel(self, pairs):
        text = f"Coppie inconsistenti considerando l'età (Severo, Grave):\n"
        for i in range(0, len(pairs), 2):
            text += f"({pairs[i] + 1}, {pairs[i + 1] + 1})"
            if i != len(pairs) - 2:
                text += ", "
        self.pairsAgeLabel.setText(text)
        
    def highlightInconsistentePatientsAgeless(self):
        pairFinder = InconsistentPairsFinder.InconsistentPairsFinder(self.parent.model.state, self.parent.severeModel.genderFilter)
        inconsistentPatients = []

        for elements in pairFinder.getInconsistentPairs4D():
            inconsistentPatients.append(elements[0])
            inconsistentPatients.append(elements[1])
        self.parent.highlightPatients(inconsistentPatients)
        self.updateInconsistentAgelessLabel(inconsistentPatients)
        

    def updateInconsistentAgelessLabel(self, pairs):
        text = f"Coppie inconsistenti:\n"
        for i in range(0, len(pairs), 2):
            text += f"({pairs[i] + 1}, {pairs[i + 1] + 1})"
            if i != len(pairs) - 2:
                text += ", "
        self.pairsAgelessLabel.setText(text)
