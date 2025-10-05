import pandas as pd

class State():
    
    __value_invervals = {
        "ETA\'" : (65, 120),
        "IADL/14": (0, 14),
        "BARTHEL": (0, 100),
        "TINETTI": (0, 30),
        "MMSE": (0,30),
        "CLASSIFICAZIONE": ("G","S"),
    }

    def __init__(self):
        self.__saved_df = pd.DataFrame()
        self.work_df = pd.DataFrame()
        self.filePath = str()
        self.amplInstallation = str()
        self.unsavedChanges = False
        self.__undo_stack = []
        self.__redo_stack = []

    def acquireData(self, filePath : str, df : pd.DataFrame):
        self.filePath = filePath
        self.__saved_df = df
        self.work_df = df.copy(deep = True)

    def acquireAMPLInstallation(self, filePath: str):
        self.amplInstallation = filePath

    def __isValueValid(self, columnName, value):
        if columnName == "SESSO":
            if value != "M" and value != "F":
                return False
            else:
                return True
        if value <  self.__value_invervals[columnName][0] or value > self.__value_invervals[columnName][1]:
            return False
        else:
            return True

    def addPatient(self, patientData : dict):
        if not self.isEmpty():
            try:
                self.work_df = pd.concat([self.work_df, pd.DataFrame([patientData])], ignore_index=True)
                self.__pushUndoAdd(self.work_df.index[-1])
                self.unsavedChanges = True
                return True
            except Exception:
                return False
        else:
            return False

    def editPatient(self, row, col_name, value):
        if not self.__isValueValid(col_name, value):
            return False
        try:
            old_value = self.work_df.at[self.work_df.index[row], col_name]
            self.work_df.at[self.work_df.index[row], col_name] = value
            self.__pushUndoEdit(row, col_name, old_value)
            self.unsavedChanges = True
            return True
        except Exception:
            return False
        
    def removePatient(self, row):
        patient_data = self.work_df.iloc[[row]].copy()
        self.work_df = self.work_df.drop(self.work_df.index[row]).reset_index(drop = True)
        self.__pushUndoRemove(patient_data, index = row)
        self.unsavedChanges = True

    def applyChanges(self):
        if not self.unsavedChanges:
            return False
        try:
            self.__saved_df = self.work_df.copy(deep = True)
            self.__undo_stack.clear()
            self.__redo_stack.clear()
            self.unsavedChanges = False
            return True
        except Exception:
            return False
    
    def abortChanges(self):
        self.work_df = self.__saved_df.copy(deep = True)
        self.__undo_stack.clear()
        self.__redo_stack.clear()
        self.unsavedChanges = False

    def __pushUndoEdit(self, row, col, old_value):
        self.__undo_stack.append(("edit", row, col, old_value))

    def __pushUndoRemove(self, patient_data, index):
        self.__undo_stack.append(("remove", patient_data, index))

    def __pushUndoAdd(self, index):
        self.__undo_stack.append(("add", index))

    def __pushRedoEdit(self, row, col, value):
        self.__redo_stack.append(("edit", row, col, value))

    def __pushRedoAdd(self, patient_data, index):
        self.__redo_stack.append(("add", patient_data, index))

    def __pushRedoRemove(self, index):
        self.__redo_stack.append(("remove", index))

    def undoLatestChange(self):
        if not self.__undo_stack:
            return
        
        undo_data = self.__undo_stack.pop()
        operation_type = undo_data[0]

        if operation_type == "edit":
            row = undo_data[1]
            col_name = undo_data[2]
            old_value = undo_data[3]
            undone_value = self.work_df.at[self.work_df.index[row], col_name]

            self.__pushRedoEdit(row, col_name, undone_value)
            self.work_df.at[self.work_df.index[row], col_name] = old_value
            
        elif  operation_type == "add":
            index = undo_data[1]
            patient_data = self.work_df.iloc[[index]].copy()
            
            self.__pushRedoAdd(patient_data, index)
            self.work_df = self.work_df.drop(self.work_df.index[index]).reset_index(drop=True)

        elif operation_type == "remove":
            patient_data = undo_data[1]
            index = undo_data[2]

            self.__pushRedoRemove(index)
            upper_bound = self.work_df.iloc[:index]
            lower_bound = self.work_df.iloc[index:]
            self.work_df = pd.concat([upper_bound, patient_data, lower_bound], ignore_index = True)

    def redoLatestUndoneChange(self):
        if not self.__redo_stack:
            return
        
        redo_data = self.__redo_stack.pop()
        operation_type = redo_data[0]

        if operation_type == "edit":
            row = redo_data[1]
            col_name = redo_data[2]
            redo_value = redo_data[3]
            self.editPatient(row, col_name, redo_value)

        elif operation_type == "add":
            patient_data = redo_data[1]
            index = redo_data[2]
            
            self.__pushUndoAdd(index)
            self.work_df = pd.concat([self.work_df, patient_data], ignore_index= True)

        elif operation_type == "remove":
            index = redo_data[1]
            patient_data = self.work_df.iloc[[index]].copy()

            self.removePatient(index)

    def isEmpty(self):
        return self.__saved_df.empty
    
    def isLoaded(self):
        if self.filePath:
            return True
        else:
            return False
        
    def getDataFrame(self):
        return self.__saved_df.copy(deep=True)
    
    def getAttributeCols(self):
        return ["IADL/14", "BARTHEL", "TINETTI", "MMSE"]
    
    def getFilePath(self):
        return self.filePath
        
    def getAMPLInstallation(self):
        return self.amplInstallation