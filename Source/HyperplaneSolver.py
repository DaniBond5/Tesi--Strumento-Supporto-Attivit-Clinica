import numpy as np
from amplpy import AMPL, add_to_path ,Environment
import State

class HyperplaneSolver():

    def __init__(self, state : State, genderFilter : str | None):
        self.__attribute_cols = state.getAttributeCols()
        add_to_path(state.getAMPLInstallation())
        self.df = self.__dfInit(state.getDataFrame())
        self.found = False
        self.genderFilter = genderFilter

    def __dfInit(self, df):
        df = df.dropna(ignore_index = True)
        df = df[df["MMSE"] > 0]
        soglie = df[df["CLASSIFICAZIONE"] == "G"][self.__attribute_cols].min()
        df = df[df[self.__attribute_cols].ge(soglie).all(axis=1)]
        
        df["IADL/14"] = np.where(df["SESSO"] == "M", (df["IADL/14"] / 14), (df["IADL/14"] / 8))
        df["MMSE"] = (df["MMSE"] / 30)
        df["BARTHEL"] = df["BARTHEL"] / 100
        df["TINETTI"] = df["TINETTI"] / 28
        return df

    def __findCoefficients(self):
        if self.genderFilter is None:
            planeDf = self.df
        elif self.genderFilter == "M" or self.genderFilter == "F":
            planeDf = self.df[self.df["SESSO"] == self.genderFilter]

        F = list(range(len(self.__attribute_cols)))
        G = planeDf[planeDf["CLASSIFICAZIONE"] == "G"].index.tolist()
        S = planeDf[planeDf["CLASSIFICAZIONE"] == "S"].index.tolist()
        P = planeDf.index.tolist()

        media_gravi = planeDf[planeDf.CLASSIFICAZIONE == "G"][self.__attribute_cols].mean()
        media_severi = planeDf[planeDf.CLASSIFICAZIONE == "S"][self.__attribute_cols].mean()
        self.centro_indici = (media_gravi + media_severi) / 2
        a = {p: (planeDf.loc[p, self.__attribute_cols] - self.centro_indici).values.tolist() for p in P}
        M = max(np.linalg.norm(vec) for vec in a.values())

        ampl = AMPL(Environment())

        ampl.eval("""          
        set F;
        set P;
        set G within P;
        set S within P;

        param a {P, F};
        param M;

        var c {F};
        var c0;
        var delta >= 0;
        var y {P} binary;

        subject to normalizzazione:
            sum {f in F} c[f]^2 = 1;

        subject to sep_G {p in G}:
            sum {f in F} c[f] * a[p,f] + c0 <= -delta + M * y[p];

        subject to sep_S {p in S}:
            sum {f in F} c[f] * a[p,f] + c0 >= delta - M * y[p];
                
        minimize num_outliers:
            sum {p in P} y[p];
        """)

        ampl.set["F"] = F
        ampl.set["P"] = P
        ampl.set["G"] = G
        ampl.set["S"] = S
        ampl.param["M"] = M

        for p in P:
            for i, _ in enumerate(self.__attribute_cols):
                ampl.param["a"][p,i] = a[p][i]

        ampl.setOption("solver", "couenne")
        ampl.solve(verbose=False)

        y_fix = {p: int(round(ampl.var["y"][p].value())) for p in P}

        ampl.eval("""
        reset;
        set F;
        set P;
        set G within P;
        set S within P;

        param a {P, F};
        param M;
        param y_fix {P} binary;

        var c {F};
        var c0;
        var delta >= 0;
        var y {P} binary;

        subject to normalizzazione:
            sum {f in F} c[f]^2 = 1;

        subject to sep_G {p in G}:
            sum {f in F} c[f] * a[p,f] + c0 <= -delta + M * y[p];

        subject to sep_S {p in S}:
            sum {f in F} c[f] * a[p,f] + c0 >= delta - M * y[p];

        subject to fix_outliers {p in P}:
            y[p] = y_fix[p];

        maximize max_margin:
            delta;
        """)

        ampl.set["F"] = F
        ampl.set["P"] = P
        ampl.set["G"] = G
        ampl.set["S"] = S
        ampl.param["M"] = M

        for p in P:
            for i, _ in enumerate(self.__attribute_cols):
                ampl.param["a"][p, i] = a[p][i]
            ampl.param["y_fix"][p] = y_fix[p]

        ampl.solve(verbose=False)

        self.__coeffs = {f: ampl.var["c"][f].value() for f in F}
        self.__c0 = ampl.var["c0"].value()
        self.__delta = ampl.var["delta"].value()
        y = {p: ampl.var["y"][p].value() for p in P}
        self.__outliers = [p for p in P if y[p] == 1]
        self.found = True
    
    def getDelta(self):
        if self.found:
            return self.__delta
        else:
            self.__findCoefficients()
            return self.__delta

    def getCoefficients(self):
        if self.found:
            return self.__coeffs, self.__c0
        else:
            self.__findCoefficients()
            return self.__coeffs, self.__c0

    def getOutliers(self):
        if self.found:
            return self.__outliers
        else:
            self.__findCoefficients()
            return self.__outliers
        
    def setGenderFilter(self, genderFilter : str | None):
        if self.genderFilter == genderFilter:
            pass
        self.genderFilter = genderFilter
        self.found = False