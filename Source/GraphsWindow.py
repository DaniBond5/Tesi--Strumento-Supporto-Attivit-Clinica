import matplotlib
import matplotlib.patches as mp
from mpl_toolkits.mplot3d import proj3d, Axes3D
matplotlib.use('QtAgg')
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QPushButton, QToolTip, QMainWindow, QWidget, QVBoxLayout, QComboBox, QHBoxLayout, QLabel, QRadioButton, QMessageBox
from matplotlib.backends.backend_qtagg import FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import numpy as np
import HyperplaneSolver, State, InconsistentPairsFinder, DominatingGFinder, NonDominatedSFinder

class MplCanvas(FigureCanvas):

    def __init__(self, parent=None, width=10, height=8, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi, layout="tight")
        self.axes = fig.add_subplot(111)
        super().__init__(fig)


class GraphsWindow(QMainWindow):
    
    def __init__(self, state : State):
        super().__init__()
        self.canvas= MplCanvas(self)
        self.state = state
        self.df = state.getDataFrame()
        self.__attributeCols = state.getAttributeCols()
        self._etichette_legenda = [
            mp.Patch(color='green', label='Grave'),
            mp.Patch(color='red', label='Severo'),
            mp.Patch(color='blue', label="Non Classificato")
        ]
        self.eventIDs = []
        self.solver = HyperplaneSolver.HyperplaneSolver(self.state, genderFilter= None)
        self.uiSetup()

    def uiSetup(self):
        self.setWindowTitle("Visualizza Grafici")
        self.setMinimumSize(1000, 800)

        mainLayout = QVBoxLayout()

        toolbar = NavigationToolbar(self.canvas, self)
        mainLayout.addWidget(toolbar)
        
        mainLayout.addWidget(self.canvas)

        hyperplaneLayout = QHBoxLayout()

        self.hyperplaneButton = QPushButton("Disegna Iperpiano")
        self.hyperplaneButton.clicked.connect(self.hyperplane)
        hyperplaneLayout.addWidget(self.hyperplaneButton)

        mainLayout.addLayout(hyperplaneLayout)

        self.graphSettingsLayoutSetup()
        mainLayout.addLayout(self.settingsLayout)

        widget = QWidget()
        widget.setLayout(mainLayout)
        self.setCentralWidget(widget)
        self.show()

    def graphSettingsLayoutSetup(self):
        self.settingsLayout = QVBoxLayout()

        genderLayout = QHBoxLayout()
        self.genderFilter = None

        maleRadioButton = QRadioButton("Maschi")
        maleRadioButton.toggled.connect(lambda : self.setGenderFilter("M"))
        genderLayout.addWidget(maleRadioButton)
        
        femaleRadioButton = QRadioButton("Femmine")
        femaleRadioButton.toggled.connect(lambda : self.setGenderFilter("F"))
        genderLayout.addWidget(femaleRadioButton)

        everyoneRadioButton = QRadioButton("Tutti")
        everyoneRadioButton.setChecked(True)
        everyoneRadioButton.toggled.connect(lambda : self.setGenderFilter(None))
        genderLayout.addWidget(everyoneRadioButton)

        self.settingsLayout.addLayout(genderLayout)

        self.criticalPatientsLayout = QHBoxLayout()
        
        dominantGButton = QPushButton("Segna Pazienti Gravi Dominanti")
        dominantGButton.clicked.connect(self.crossDominantGPatients)
        self.criticalPatientsLayout.addWidget(dominantGButton)

        nonDominatedSButton = QPushButton("Segna Pazienti Severi Non Dominati")
        nonDominatedSButton.clicked.connect(self.crossNonDominatedSPatients)
        self.criticalPatientsLayout.addWidget(nonDominatedSButton)

        inconsistentPairsAgeButton = QPushButton("Segna Pazienti Parte di Coppie Inconsistenti Considerando L'età")
        inconsistentPairsAgeButton.clicked.connect(self.crossInconsistentPairsAge)
        self.criticalPatientsLayout.addWidget(inconsistentPairsAgeButton)

        inconsistentPairsAgelessButton = QPushButton("Segna Pazienti Parte di Coppie Inconsistenti Ignorando L'età")
        inconsistentPairsAgelessButton.clicked.connect(self.crossInconsistentPairsAgeless)
        self.criticalPatientsLayout.addWidget(inconsistentPairsAgelessButton)
        
        for i in range(self.criticalPatientsLayout.count()):
            self.criticalPatientsLayout.itemAt(i).widget().setEnabled(False)
        self.settingsLayout.addLayout(self.criticalPatientsLayout)

        selectionLayout = QHBoxLayout()
        selectionLayout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        scatter2DLayout = QVBoxLayout()

        scatter2DTitleLabel = QLabel("Scatter 2D")
        scatter2DLayout.addWidget(scatter2DTitleLabel)

        x_Label2D = QLabel("Seleziona Indice Asse X")
        scatter2DLayout.addWidget(x_Label2D)

        x_CBox2d = QComboBox()
        x_CBox2d.addItem("ETA'")
        x_CBox2d.addItems(self.__attributeCols)
        scatter2DLayout.addWidget(x_CBox2d)
        
        y_Label2D = QLabel("Seleziona Indice Asse Y")
        scatter2DLayout.addWidget(y_Label2D)

        y_CBox2d = QComboBox()
        y_CBox2d.addItem("ETA'")
        y_CBox2d.addItems(self.__attributeCols)
        scatter2DLayout.addWidget(y_CBox2d)
        
        scatter2d_button = QPushButton("Disegna Scatter Plot 2D")
        scatter2d_button.clicked.connect(lambda : self.show2DScatterPlot(x_CBox2d.currentText(), y_CBox2d.currentText()))
        scatter2DLayout.addWidget(scatter2d_button)

        selectionLayout.addLayout(scatter2DLayout)

        scatter3DLayout = QVBoxLayout()

        scatter3DTitleLabel = QLabel("Scatter 3D")
        scatter3DTitleLabel
        scatter3DLayout.addWidget(scatter3DTitleLabel)

        x_Label3D = QLabel("Scegli Indice Asse X")
        scatter3DLayout.addWidget(x_Label3D)

        x_CBox3d = QComboBox()
        x_CBox3d.addItem("ETA'")
        x_CBox3d.addItems(self.__attributeCols)
        scatter3DLayout.addWidget(x_CBox3d)

        y_Label3D = QLabel("Scegli Indice asse Y")
        scatter3DLayout.addWidget(y_Label3D)

        y_CBox3d = QComboBox()
        y_CBox3d.addItem("ETA'")
        y_CBox3d.addItems(self.__attributeCols)
        scatter3DLayout.addWidget(y_CBox3d)

        z_Label3D = QLabel("Seleziona Indice Asse Z")
        scatter3DLayout.addWidget(z_Label3D)

        z_CBox3d = QComboBox()
        z_CBox3d.addItem("ETA'")
        z_CBox3d.addItems(self.__attributeCols)
        scatter3DLayout.addWidget(z_CBox3d)

        scatter3d_button = QPushButton("Disegna Scatter Plot 3D")
        scatter3d_button.clicked.connect(lambda : self.show3DScatterPlot(x_CBox3d.currentText(), y_CBox3d.currentText(), z_CBox3d.currentText()))
        scatter3DLayout.addWidget(scatter3d_button)

        selectionLayout.addLayout(scatter3DLayout)

        self.settingsLayout.addLayout(selectionLayout)

    def setGenderFilter(self, genderFilter : str | None):
        if genderFilter == self.genderFilter:
            pass
        self.genderFilter = genderFilter
        self.solver.setGenderFilter(genderFilter)

    def crossDominantGPatients(self):
        if self.checkAMPLInstallation():
            GFinder = DominatingGFinder.DominatingGFinder(self.state, self.genderFilter)
            self.crossPatients(GFinder.findDominatingGPatients())
        
    def crossNonDominatedSPatients(self):
        if self.checkAMPLInstallation():
            SFinder = NonDominatedSFinder.NonDominatedSFinder(self.state, self.genderFilter)
            self.crossPatients(SFinder.findNonDominatedSPatients())

    def crossInconsistentPairsAge(self):
        if self.checkAMPLInstallation():
            pairsFinder = InconsistentPairsFinder.InconsistentPairsFinder(self.state, self.genderFilter)
            ids = []
            for pairs in pairsFinder.getInconsistentPairs4D():
                ids.append(pairs[0])
                ids.append(pairs[1])
            self.crossPatients(ids)

    def crossInconsistentPairsAgeless(self):
        if self.checkAMPLInstallation():
            pairsFinder = InconsistentPairsFinder.InconsistentPairsFinder(self.state, self.genderFilter)
            ids = []
            for pairs in pairsFinder.getInconsistentPairs5D():
                ids.append(pairs[0])
                ids.append(pairs[1])
            self.crossPatients(ids)

    def crossPatients(self, ids):
        patients_df = self.plottingDf.loc[self.plottingDf.index.isin(ids)]

        xValues = patients_df[self.x_col].values
        yValues = patients_df[self.y_col].values

        if isinstance(self.canvas.axes, Axes3D):
            zValues = patients_df[self.z_col].values
            self.canvas.axes.scatter(xValues, yValues, zValues, marker='x', c='black', s=100)
        else:
            self.canvas.axes.scatter(xValues, yValues, marker='x', c='black', s=100)

        self.canvas.draw()

    def resetCanvas(self):
        self.canvas.axes.clear()
        self.canvas.figure.clear()
        for id in self.eventIDs:
            self.canvas.mpl_disconnect(id)
        self.eventIDs.clear()
        self.hyperplaneButton.setChecked(False)
        for i in range(self.criticalPatientsLayout.count()):
            self.criticalPatientsLayout.itemAt(i).widget().setEnabled(True)
        
    def checkAMPLInstallation(self):
        if not self.state.getAMPLInstallation():
            msg = QMessageBox(self)
            msg.setWindowTitle("Attenzione!")
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setText("Non è stata caricata un'installazione AMPL, funzione non disponibile!")
            msg.setStandardButtons(QMessageBox.StandardButton.Ok)
            msg.exec()
            return False
        else:
            return True

    def hyperplane(self):
        if self.checkAMPLInstallation():
            if isinstance(self.canvas.axes, Axes3D):
                self._hyperplane3d()
            else:
                self._hyperplane2d()

    def _hyperplane2d(self):
        if self.x_col == "ETA'" or self.y_col == "ETA'":
            msg = QMessageBox(self)
            msg.setWindowTitle("Attenzione!")
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setText("Il disegno della retta richiede di scegliere 2 indici di valutazione sugli assi.")
            msg.setStandardButtons(QMessageBox.StandardButton.Ok)
            msg.exec()
            return

        coeffs, c0 = self.solver.getCoefficients()
        centro_indici = self.solver.centro_indici

        scales = {
            "IADL/14": 14 if self.genderFilter == "M" else 8,
            "MMSE": 30,
            "BARTHEL": 100,
            "TINETTI": 28
        }

        coeffs_abs = {}
        for i, col in enumerate(self.__attributeCols):
            coeffs_abs[col] = coeffs[i] / (1.0 / scales[col])

        d_abs = c0 - sum(coeffs_abs[col] * (centro_indici[i] * scales[col])
                        for i, col in enumerate(self.__attributeCols))

        c_x = coeffs_abs[self.x_col]
        c_y = coeffs_abs[self.y_col]

        x_vals = np.linspace(self.df[self.x_col].min(), self.df[self.x_col].max(), 10)
        y_vals = np.linspace(self.df[self.y_col].min(), self.df[self.y_col].max(), 10)

        if c_y != 0:
            y_vals = (-c_x * x_vals - d_abs) / c_y
        else:
            y_vals = np.full_like(x_vals, np.nan)

        self.canvas.axes.plot(x_vals, y_vals, color='blue', label='Iperpiano (2D)')

        outliers = self.solver.getOutliers()
        x_out = self.df.loc[outliers, self.x_col]
        y_out = self.df.loc[outliers, self.y_col]
        self.canvas.axes.plot(x_out, y_out, 'rx', markersize=8, label='Outlier')

        self.canvas.draw()
    
    def _hyperplane3d(self):
        if self.x_col == "ETA'" or self.y_col == "ETA'" or self.z_col == "ETA'":
            msg = QMessageBox(self)
            msg.setWindowTitle("Attenzione!")
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setText("Il disegno dell'iperpiano richiede di scegliere 3 indici di valutazione sugli assi.")
            msg.setStandardButtons(QMessageBox.StandardButton.Ok)
            msg.exec()
            return

        coeffs, c0 = self.solver.getCoefficients()
        centro_indici = self.solver.centro_indici

        scales = {
            "IADL/14": 14 if self.genderFilter == "M" else 8,
            "MMSE": 30,
            "BARTHEL": 100,
            "TINETTI": 28
        }

        coeffs_abs = {}
        for i, col in enumerate(self.__attributeCols):
            coeffs_abs[col] = coeffs[i] / (1.0 / scales[col])

        d_abs = c0 - sum(coeffs_abs[col] * (centro_indici[i] * scales[col])
                    for i, col in enumerate(self.__attributeCols))

        c_x = coeffs_abs[self.x_col]
        c_y = coeffs_abs[self.y_col]
        c_z = coeffs_abs[self.z_col]
            
        x_vals = np.linspace(self.df[self.x_col].min(), self.df[self.x_col].max(), 10)
        y_vals = np.linspace(self.df[self.y_col].min(), self.df[self.y_col].max(), 10)
        X, Y = np.meshgrid(x_vals, y_vals)
            
        if c_z != 0:
           Z = (-c_x * X - c_y * Y - d_abs) / c_z
        else:
            Z = np.full_like(X, c_z)
        self.canvas.axes.plot_surface(X, Y, Z, alpha=0.3, color='blue', edgecolor='none', label='Iperpiano')

        outliers = self.solver.getOutliers()
        x_out = self.df.loc[outliers, self.x_col]
        y_out = self.df.loc[outliers, self.y_col]
        z_out = self.df.loc[outliers, self.z_col]
        self.canvas.axes.plot(x_out, y_out, z_out, 'rx', markersize=8, label='Outlier')

        self.canvas.draw()

    def show2DScatterPlot(self, x_col : str, y_col : str):
        self.resetCanvas()
        self.criticalPatientsLayout.setEnabled(True)

        self.x_col = x_col
        self.y_col = y_col

        self.plottingDf = self.df
        if self.genderFilter is not None:
            self.plottingDf = self.df[self.df["SESSO"] == self.genderFilter]

        colori = self.plottingDf['CLASSIFICAZIONE'].map({"G": 'green', "S": 'red'}).fillna("blue")

        self._x = self.plottingDf[x_col].values
        self._y = self.plottingDf[y_col].values

        self.canvas.axes = self.canvas.axes.figure.add_subplot(111)
        self.canvas.axes.grid()
        self.canvas.axes.set_ylim(self.df[y_col].min() - 5, self.df[y_col].max() + 5)
        self.canvas.axes.scatter(self.plottingDf[x_col], self.plottingDf[y_col], c = colori, picker = 5)
        self.canvas.axes.set_title(f"{x_col} / {y_col}")
        self.canvas.axes.set_xlabel(x_col)
        self.canvas.axes.set_ylabel(y_col)
        self.canvas.axes.legend(
                            handles=self._etichette_legenda,
                            loc="upper left",
                            bbox_to_anchor=(1.05, 1)
                        )
        self.eventIDs.append(self.canvas.mpl_connect("motion_notify_event", self.pointHovered2D))
        self.canvas.draw()

    def show3DScatterPlot(self, x_col : str, y_col: str, z_col: str):
        self.resetCanvas()
        self.criticalPatientsLayout.setEnabled(True)

        self.x_col = x_col
        self.y_col = y_col
        self.z_col = z_col

        self.canvas.axes = self.canvas.figure.add_subplot(111, projection="3d")

        self.plottingDf = self.df
        if self.genderFilter is not None:
            self.plottingDf = self.df[self.df["SESSO"] == self.genderFilter]

        colori = self.plottingDf['CLASSIFICAZIONE'].map({"G": 'green', "S": 'red'}).fillna("blue")

        self._x = self.plottingDf[x_col].values
        self._y = self.plottingDf[y_col].values
        self._z = self.plottingDf[z_col].values

        self.canvas.axes.set_zlim(self.df[z_col].min() - 5, self.df[z_col].max() + 5)
        self.canvas.axes.scatter(self.plottingDf[x_col], self.plottingDf[y_col], self.plottingDf[z_col], c = colori, picker = 5)
        self.canvas.axes.set_title(f"{x_col} - {y_col} - {z_col}")
        self.canvas.axes.grid()
        self.canvas.axes.set_xlabel(x_col)
        self.canvas.axes.set_ylabel(y_col)
        self.canvas.axes.set_zlabel(z_col)
        self.canvas.axes.legend(
                        handles=self._etichette_legenda,
                        loc="upper left",
                        bbox_to_anchor=(1.05, 1)
                    )        
        self.eventIDs.append(self.canvas.mpl_connect("motion_notify_event", self.pointHovered3d))
        self.canvas.draw()

    def pointHovered2D(self, event):
        if event.inaxes != self.canvas.axes:
            return
        
        x_mouse, y_mouse = event.x, event.y # coordinate in cui è posizionato il cursore

        points = np.column_stack((self._x, self._y)) # column_stack prende due array 1D e crea una struttura dati 2D
        pointsCord = self.canvas.axes.transData.transform(points) # transform prende i dati del column stack e li trasforma in coordinate del grafico

        distances = np.hypot(pointsCord[:, 0] - x_mouse, pointsCord[:,1] - y_mouse) # Calcolo della distanza euclidea dal cursore a tutti i punti del grafico
        self.showClosestPointToolTip(event, distances)

    def pointHovered3d(self, event):
        if event.inaxes != self.canvas.axes:
            return

        x_mouse, y_mouse = event.x, event.y

        points2D = []
        for x, y, z in zip(self._x, self._y, self._z):
            x2d, y2d, _ = proj3d.proj_transform(x, y, z, self.canvas.axes.get_proj())
            x_disp, y_disp = self.canvas.axes.transData.transform((x2d, y2d))
            points2D.append((x_disp, y_disp))

        # Trova il punto più vicino al mouse
        distances = [np.hypot(x_mouse - x, y_mouse - y) for x, y in points2D]
        self.showClosestPointToolTip(event, distances)

    def showClosestPointToolTip(self, event, distances):
        min_id = np.argmin(distances)
        if distances[min_id] < 10: # soglia per la distanza che fa attivare la tooltip (e la disattiva quando si allontana)
            info = f"Dati Paziente:\n"
            info += self.plottingDf.iloc[min_id].to_string()
            QToolTip.showText(event.guiEvent.globalPosition().toPoint(), info)
        else:
            QToolTip.hideText()