import State
import pandas as pd
pd.options.mode.chained_assignment = None 
import numpy as np
from amplpy import AMPL, add_to_path


class DominatingGFinder():

    def __init__(self, state : State, genderFilter : str | None):
        self.df = self.__dfInit(state.getDataFrame(), genderFilter)
        add_to_path(state.getAMPLInstallation())
        self.attributeCols = state.getAttributeCols()

    def __dfInit(self, df, filter):
        df.dropna()
        df = df[df["MMSE"] > 0]
        df = df[df["CLASSIFICAZIONE"] == "G"]
        if filter == "M" or filter == "F":
            df = df[df["SESSO"] == filter]
        df["IADL/14"] = np.where(df["SESSO"] == "M", (df["IADL/14"] / 14), (df["IADL/14"] / 8))
        df["MMSE"] = (df["MMSE"] / 30)
        df["BARTHEL"] = df["BARTHEL"] / 100
        df["TINETTI"] = df["TINETTI"] / 28
        return df

    def findDominatingGPatients(self):
        
        valori = self.df[self.attributeCols].to_numpy()
        n, d = valori.shape

        modello = """
            set P;                # pazienti
            set K;                # dimensioni degli attributi

            param val {P,K};      # valori attributi

            var x {P} binary;     # x[j] = 1 se j è un vertice
            var lambda {P,P} >= 0;
            var eps {P,K} >= 0;

            # vincolo: le lambda di ogni j sommano a 1 se x[j] = 0
            subject to convex_sum {j in P}:
                sum {i in P: i != j} lambda[i,j] = 1 - x[j];

            # vincolo: combinazione convessa ricostruisce j
            subject to convex_repr {j in P, k in K}:
                sum {i in P: i != j} lambda[i,j] * val[i,k] + eps[j,k] = val[j,k];

            # obiettivo: minimizzare il numero di vertici
            minimize num_vertices:
                sum {i in P} x[i];
        """
        
        ampl = AMPL()
        ampl.eval(modello)

        idPazienti = list(range(1, n + 1))
        idDim = list(range(1, d + 1))
        ampl.set["P"] = idPazienti
        ampl.set["K"] = idDim

        for i, pid in enumerate(idPazienti):
            for k, kid in enumerate(idDim):
                ampl.param["val"][pid, kid] = valori[i, k]

        ampl.solve(verbose=False, solver="cplex")

        risultati = ampl.get_variable("x").get_values().to_dict()
        vertici = [i - 1 for i, val in risultati.items() if val == 1]
        idVertici = self.df.iloc[vertici].index.tolist()
        return idVertici