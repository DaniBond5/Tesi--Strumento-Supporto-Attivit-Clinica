from PyQt6.QtWidgets import QWidget, QGridLayout, QVBoxLayout, QSpinBox, QDoubleSpinBox, QPushButton, QLabel
from PyQt6.QtCore import Qt

class ThresholdWidget(QWidget):
    def __init__(self, parent : QWidget):
        super().__init__(parent)
        self.parent = parent
        self.df = self.parent.model.state.getDataFrame()
        self.dfDict = self.df.to_dict(orient='index')
        self.attributeCols = self.parent.model.state.getAttributeCols()
        self.thresholds = self.df[(self.df["CLASSIFICAZIONE"] == "G") & (self.df["MMSE"] > 0)][self.attributeCols].min()
        self.setup()

    def setup(self):
        mainLayout = QVBoxLayout()

        mainLayout.addWidget(QLabel("Inserisci valori per evidenziazione soglie"), alignment=Qt.AlignmentFlag.AlignCenter)
        self.thresholdLayoutSetup()
        mainLayout.addLayout(self.thresholdLayout)

        thresholdButton = QPushButton("Evidenzia valori sotto soglia")
        thresholdButton.clicked.connect(self.highlightCells)
        mainLayout.addWidget(thresholdButton)

        self.setLayout(mainLayout)

    def thresholdLayoutSetup(self):
        self.thresholdLayout = QGridLayout()
        
        self.thresholdLayout.addWidget(QLabel("Soglia IADL [0-14]"), 0, 0)
        self.iadlSBox = QSpinBox()
        self.iadlSBox.setRange(0, 14)
        self.iadlSBox.setValue(int(self.thresholds["IADL/14"]))
        self.iadlSBox.valueChanged.connect(lambda : self.updateThresholds("IADL/14", self.iadlSBox.value()))
        self.thresholdLayout.addWidget(self.iadlSBox, 1, 0)

        self.thresholdLayout.addWidget(QLabel("Soglia Barthel [0-100]"), 0, 1)
        self.barthelSBox = QSpinBox()
        self.barthelSBox.setRange(0, 100)
        self.barthelSBox.setValue(int(self.thresholds["BARTHEL"]))
        self.barthelSBox.valueChanged.connect(lambda : self.updateThresholds("BARTHEL", self.barthelSBox.value()))
        self.thresholdLayout.addWidget(self.barthelSBox, 1, 1)

        self.thresholdLayout.addWidget(QLabel("Soglia Tinetti [0-30]"), 0, 2)
        self.tinettiSBox = QSpinBox()
        self.tinettiSBox.setRange(0, 30)
        self.tinettiSBox.setValue(int(self.thresholds["TINETTI"]))
        self.tinettiSBox.valueChanged.connect(lambda : self.updateThresholds("TINETTI", self.tinettiSBox.value()))
        self.thresholdLayout.addWidget(self.tinettiSBox, 1, 2)

        self.thresholdLayout.addWidget(QLabel("Soglia MMSE [0-30]"), 0, 3)
        self.mmseSBox = QDoubleSpinBox()
        self.mmseSBox.setRange(0, 30)
        self.mmseSBox.setValue(self.thresholds["MMSE"])
        self.mmseSBox.valueChanged.connect(lambda : self.updateThresholds("MMSE", self.mmseSBox.value()))
        self.thresholdLayout.addWidget(self.mmseSBox, 1, 3)

    def updateThresholds(self, column, value):
        self.thresholds[column] = value

    def highlightCells(self):
        columns = list(self.df.columns)
        resultDict = {}
        for i in range(len(self.dfDict)):
            entry = self.dfDict.get(i)
            if entry:
                cols = []
                for key, value in entry.items():
                    if key in self.attributeCols and value < self.thresholds[key]:
                        cols.append(columns.index(key))
                if cols:
                    resultDict[i] = cols
        
        self.parent.clearHighlightedCells()
        self.parent.highlightCells(resultDict)
