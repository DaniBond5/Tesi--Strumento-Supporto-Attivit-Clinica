from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QVBoxLayout, QPushButton, QMainWindow
import pandas as pd
import DataFrameTableModel, DataFrameTableView

class DataFrameTableWidget(QWidget):
    
    def __init__(self, parent : QMainWindow, model : DataFrameTableModel):
        QWidget.__init__(self, parent)
        self.parent = parent
        self.model = model
        self.table = DataFrameTableView.DataFrameTableView(self, self.model)
        self.setup()

    def setup(self):
        mainLayout = QVBoxLayout()

        changesLayout = QHBoxLayout()

        saveButton = QPushButton("Salva Modifiche")
        saveButton.clicked.connect(self.saveChanges)
        changesLayout.addWidget(saveButton)
        
        self.deleteButton = QPushButton("Rimuovi Paziente Selezionato")
        self.deleteButton.clicked.connect(lambda : self.model.removeRowAt(self.table.getSelectedRow()))
        changesLayout.addWidget(self.deleteButton)

        revertButton = QPushButton("Annulla Tutte Le Modifiche")
        revertButton.clicked.connect(self.model.resetModel)
        changesLayout.addWidget(revertButton)

        undoButton = QPushButton("Annulla Ultima Modifica")
        undoButton.clicked.connect(self.model.undoLatestChange)
        changesLayout.addWidget(undoButton)

        redoButton = QPushButton("Ripeti Ultima Modifica Annullata")
        redoButton.clicked.connect(self.model.redoLatestUndoneChange)
        changesLayout.addWidget(redoButton)
        
        mainLayout.addLayout(changesLayout)

        tableLayout = QHBoxLayout()

        tableLayout.addWidget(self.table)

        mainLayout.addLayout(tableLayout)

        details_layout = QHBoxLayout()
        
        self.columnLabels = []
        self.includedColumns = []
        for column in self.model.state.getAttributeCols():
            self.includedColumns.append(column)
            label = QLabel(f"{column}: ")
            details_layout.addWidget(label)
            self.columnLabels.append(label)
        
        mainLayout.addLayout(details_layout)

        self.setLayout(mainLayout)        

    def saveChanges(self):
        success = self.model.state.applyChanges()
        if success:
            self.parent.showConfirmMessage("Modifiche salvate!")
        else:
            self.parent.showErrorMessage("Errore durante il salvataggio delle modifiche!")

    def updateLabels(self, row):
        df = self.model.state.work_df

        for i, column in enumerate(self.includedColumns):
            value = df.iloc[row][column]
            if pd.api.types.is_numeric_dtype(df[column]) and 'CLASSIFICAZIONE' in df.columns:
                severiSup = df[(df[column] >= value) & (df['CLASSIFICAZIONE'] == "S")].shape[0]
                graviSup = df[(df[column] >= value) & (df['CLASSIFICAZIONE'] == "G")].shape[0]
                severiInf = df[(df[column] <= value) & (df ['CLASSIFICAZIONE'] == "S")].shape[0]
                graveInf = df[(df[column] <= value) & (df['CLASSIFICAZIONE'] == "G")].shape[0]
            self.columnLabels[i].setText(f"{column}: {value}\n"
                                        f"Severi con ≥ {value}: {severiSup} su {len(df)}\n"
                                        f"Gravi con ≥ {value}: {graviSup} su {len(df)}\n"
                                        f"Severi con ≤ {value}: {severiInf} su {len(df)}\n"
                                        f"Gravi con ≤ {value}: {graveInf} su {len(df)}")
