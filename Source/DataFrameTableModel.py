from PyQt6 import QtCore
from PyQt6.QtCore import Qt
import State

class DataFrameTableModel(QtCore.QAbstractTableModel):

    def __init__(self):
        super().__init__()
        self.state = State.State()
        self.highlightedCells = {}

    def data(self, index, role):
        if role == Qt.ItemDataRole.DisplayRole or role == Qt.ItemDataRole.EditRole:
            value = self.state.work_df.iloc[index.row(), index.column()]
            return str(value)
        
    def setData(self, index, value, role):
        if role == Qt.ItemDataRole.EditRole:
            try:
                df = self.state.work_df
                row = index.row()
                col_name = df.columns[index.column()]
                
                converted_value = type(df[col_name].iloc[0])(value)
                edit_success = self.state.editPatient(row, col_name, converted_value)
                if edit_success:
                    self.dataChanged.emit(index, index, [Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole])
                    return True
            except Exception:
                return False
        return False

    def rowCount(self, index):
        return self.state.work_df.shape[0]

    def columnCount(self, index):
        return self.state.work_df.shape[1]

    def flags(self, index):
        return Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsEditable

    def headerData(self, section, orientation, role):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self.state.work_df.columns[section])

            if orientation == Qt.Orientation.Vertical:
                return str(section + 1)
    
    def removeRowAt(self, row):
        if 0 <= row < self.rowCount(None):
            self.beginRemoveRows(QtCore.QModelIndex(), row, row)
            self.state.removePatient(row)
            self.endRemoveRows()
    
    def addPatient(self, patientData : dict):
        oldRows = self.rowCount(None)
        success = self.state.addPatient(patientData)
        if success:
            self.beginInsertRows(QtCore.QModelIndex(), oldRows, oldRows)
            self.endInsertRows()
        return success

    def resetModel(self):
        self.beginResetModel()
        self.state.abortChanges()
        self.endResetModel()

    def undoLatestChange(self):
        self.beginResetModel()
        self.state.undoLatestChange()
        self.endResetModel()

    def redoLatestUndoneChange(self):
        self.beginResetModel()
        self.state.redoLatestUndoneChange()
        self.endResetModel()