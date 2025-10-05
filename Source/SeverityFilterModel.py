from PyQt6.QtCore import QSortFilterProxyModel, Qt
import pandas as pd
from PyQt6.QtGui import QColor

class SeverityFilterModel(QSortFilterProxyModel):
    def __init__(self, severity: bool):
        super().__init__()
        self.severity = severity
        self.genderFilter = None
        self.highlightedRows = set()
        self.highlightedCells = {}

    def filterAcceptsRow(self, row, sourceParent):
        model = self.sourceModel()
        df = model.state.work_df
    
        colClassificazione = df.columns.get_loc("CLASSIFICAZIONE")
        severity = df.iloc[row, colClassificazione]
        if pd.isna(severity):
            return False
        
        if str(severity) != ("S" if self.severity else "G"):
            return False
        
        if self.genderFilter is not None:
            genderCol = model.state.work_df.columns.get_loc("SESSO")
            ind = model.index(row, genderCol)
            if model.data(ind, Qt.ItemDataRole.DisplayRole) != self.genderFilter:
                return False
            
        return True

    def clearHighlightedRows(self):
        self.highlightedRows.clear()
        topLeft = self.index(0, 0)
        bottomRight = self.index(self.rowCount() - 1, self.columnCount() - 1)
        self.dataChanged.emit(topLeft, bottomRight, [Qt.ItemDataRole.BackgroundRole])
        
    def data(self, index, role):
        if index.row() in self.highlightedRows:
            if role == Qt.ItemDataRole.BackgroundRole:
                return QColor("#E0CC18")
            elif role == Qt.ItemDataRole.ForegroundRole:
                return QColor("#111827")

        if (index.row(), index.column()) in self.highlightedCells:
            if role == Qt.ItemDataRole.BackgroundRole:
                return self.highlightedCells[(index.row(), index.column())]
            elif role == Qt.ItemDataRole.ForegroundRole:
                return QColor("#FFFFFF")

        return super().data(index, role)
    
    def setGenderFilter(self, gender: str | None):
        self.genderFilter = gender
        self.invalidateFilter()

    def highlightRows(self, rows):
        for row in rows:
            proxy_row = self.mapFromSource(self.sourceModel().index(row, 0)).row()
            if proxy_row != -1:
                self.highlightedRows.add(proxy_row)
        topLeft = self.index(0, 0)
        bottomRight = self.index(self.rowCount() - 1, self.columnCount() - 1)
        self.dataChanged.emit(topLeft, bottomRight, [Qt.ItemDataRole.BackgroundRole])
    
    def highlightCells(self, cells : dict):
        color = QColor("#CE3B21")
        for row, cols in cells.items():
            for col in cols:
                index = self.mapFromSource(self.sourceModel().index(row, col))
                if index.isValid():
                    self.highlightedCells[(index.row(), index.column())] = color
        topLeft = self.index(0, 0)
        bottomRight = self.index(self.rowCount() - 1, self.columnCount() - 1)
        self.dataChanged.emit(topLeft, bottomRight, [Qt.ItemDataRole.BackgroundRole])

    def clearHighlightedCells(self):
        self.highlightedCells.clear()
        topLeft = self.index(0, 0)
        bottomRight = self.index(self.rowCount() - 1, self.columnCount() - 1)
        self.dataChanged.emit(topLeft, bottomRight, [Qt.ItemDataRole.BackgroundRole])