import pandas as pd
pd.options.mode.chained_assignment = None 
import numpy as np
import State
from amplpy import AMPL, add_to_path

class NonDominatedSFinder():

    def __init__(self, state : State, genderFilter : str | None):
        self.df = self.__dfInit(state.getDataFrame(), genderFilter)
        add_to_path(state.getAMPLInstallation())
        self.__attributeCols = state.getAttributeCols()
        self.__attributeCols.append("ETA'")

    def __dfInit(self, df, genderFilter):
        df.dropna()
        df = df[df['MMSE'] > 0]
        df = df[df["CLASSIFICAZIONE"] == "S"]
        if genderFilter == "M" or genderFilter == "F":
            df = df[df["SESSO"] == genderFilter]
        df["IADL/14"] = np.where(df["SESSO"] == "M", (df["IADL/14"] / 14), (df["IADL/14"] / 8))
        df["MMSE"] = (df["MMSE"] / 30)
        df["BARTHEL"] = df["BARTHEL"] / 100
        df["TINETTI"] = df["TINETTI"] / 28
        return df

    def findNonDominatedSPatients(self):
        valori = self.df[self.__attributeCols].to_numpy()
        n = len(self.df)
        dominanti = []
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                if all(valori[i] <= valori[j]) and any(valori[i] < valori[j]):
                    dominanti.append((i + 1, j + 1))

        modello = """
        set S;               # pazienti Severi
        set D within {S, S}; # (i,j) i domina j

        var x {S} binary;    # x[i] = 1 se paziente i non è dominato

        maximize totale_non_dominati:
            sum {i in S} x[i];

        subject to dominati {i in S}:
            sum{j in S: (i,j) in D} x[j] >= 1;
        """

        ampl = AMPL()
        ampl.eval(modello)
        ampl.option["solver"] = "cbc"

        idPazienti = list(range(1, n + 1))
        ampl.set["S"] = idPazienti
        ampl.set["D"] = dominanti

        ampl.solve(verbose=False)

        risultati = ampl.get_variable("x").get_values().to_dict()
        nonDominati = [i - 1 for i, val in risultati.items() if val == 1]  
        idNonDominati = self.df.iloc[nonDominati].index.tolist()

        return idNonDominati
