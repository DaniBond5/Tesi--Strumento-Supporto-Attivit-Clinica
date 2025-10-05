import State

class InconsistentPairsFinder():
    
    def __init__(self, state : State, genderFilter : str | None):
        df = self.__dfInit(state.getDataFrame(), genderFilter)
        gravi =  df[df['CLASSIFICAZIONE'] == "G"]
        severi = df[df["CLASSIFICAZIONE"] == "S"]
        self.GDict = gravi.dropna().to_dict(orient='index')
        self.SDict = severi.dropna().to_dict(orient='index')
        self.attributeCols = state.getAttributeCols()

    def __dfInit(self, df, filter):
        df.dropna()
        df = df[df["MMSE"] > 0]
        if filter is not None:
            df = df[df["SESSO"] == filter]
        return df

    def getInconsistentPairs4D(self):
        inconsistentPairs = []

        for sKey in self.SDict.keys():
            severo = self.SDict.get(sKey)
            for gKey in self.GDict.keys():
                grave = self.GDict.get(gKey)
                if all(severo[col] >= grave[col] for col in self.attributeCols):
                    inconsistentPairs.append((sKey, gKey))
        return inconsistentPairs

    def getInconsistentPairs5D(self):
        inconsistentPairs = []

        for sKey in self.SDict.keys():
            severo = self.SDict.get(sKey)
            for gKey in self.GDict.keys():
                grave = self.GDict.get(gKey)
                if all(severo[col] >= grave[col] for col in self.attributeCols) and severo["ETA'"] > grave["ETA'"]:
                    inconsistentPairs.append((sKey, gKey))
        return inconsistentPairs