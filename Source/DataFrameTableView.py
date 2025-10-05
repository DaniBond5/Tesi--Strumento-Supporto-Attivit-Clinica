from PyQt6.QtWidgets import QTableView, QMenu
from PyQt6.QtCore import Qt
import DataFrameTableModel

class DataFrameTableView(QTableView):

    def __init__(self, parent, model : DataFrameTableModel):
        super().__init__(parent)
        self.model = model
        self.parent = parent
        self.setup()

    def setup(self):
        self.setModel(self.model)
        self.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QTableView.SelectionMode.SingleSelection)
        self.selectionModel().selectionChanged.connect(lambda : self.parent.updateLabels(self.getSelectedRow()))
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.rightClickMenu)

    def getSelectedRow(self):
        if not self.selectionModel().selectedRows():
            return -1
        return self.selectionModel().selectedRows()[0].row()

    def rightClickMenu(self, position):
        i = self.indexAt(position)
        if not i.isValid():
            return
        menu = QMenu()
        delete_action = menu.addAction("Elimina Paziente")
        action = menu.exec(self.viewport().mapToGlobal(position))
        if action == delete_action:
            selected_row = i.row()
            self.model.removeRowAt(selected_row)