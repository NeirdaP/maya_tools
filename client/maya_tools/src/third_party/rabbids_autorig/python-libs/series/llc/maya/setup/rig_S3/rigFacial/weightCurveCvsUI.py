# -*- coding: utf-8 -*-
'''
Created on 28 oct. 2015

@author: ogeorges
'''
from functools import partial
from maya.OpenMayaUI import MQtUtil
from os import path

from uas.common.ui.qt_abstraction import Qt
from uas.common.ui.qt_abstraction import QMainWindow, QFrame, QButtonGroup
import shiboken2 as shiboken

from series.llc.maya.setup.rig_S3.rigFacial.core import dynChain
from series.llc.maya.setup.rig_S3.rigFacial.foundations import guiLib
from series.llc.maya.setup.rig_S3.rigFacial.foundations.decorators import undoable
from series.llc.maya.setup.rig_S3.rigFacial.foundations.guiLib import QtUtils
from series.llc.maya.setup.rig_S3.rigFacial.weightCurveCvs import Ui_FrameWeightCurveCvs


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2015 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class WeightCurveCvsUI(QFrame, Ui_FrameWeightCurveCvs, QtUtils):
    """Class to handle the Ui of the weight curve cvs engine
    """
    def __init__(self, parent=None):
        """
        """
        parent = parent or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QFrame.__init__(self, parent)
        self.setupUi(self)
        if isinstance(parent, QMainWindow):
            self.setWindowFlags(Qt.Window)

        # Variables
        #
        self.smoothBindedCurve = ''
        self.method = 'Quadratic'
        self.threshold = 0.01
        self.recomputeWeights = True
        self.smoothWeights = False
        self.iterations = 1
        # UI updates
        #
        self.iconsPath = path.join(path.dirname(__file__), "icons")
        res = guiLib.Ressources(self.iconsPath)
        self.setWindowIcon(res.icon('weightCurveCvs'))
        # Creation of QGroupBox to manipulate radioButtons easily
        #
        self.methodGrp = QButtonGroup(self)
        self.methodGrp.addButton(self.radioButtonQuadratic)
        self.methodGrp.addButton(self.radioButtonLinear)
        self.methodGrp.setExclusive(True)
        self.methodGrp.setObjectName('buttonGroupMethod')
        # callbacks
        #
        self.pushButtonSelectSmoothBindedCurve.clicked.connect(partial(guiLib.selectNodeCallback, self.lineEditSmoothBindedCurve, 'smoothBindedCurve', self))
        self.lineEditSmoothBindedCurve.textChanged.connect(partial(guiLib.lineEditTextChangedCallback, self.lineEditSmoothBindedCurve, 'smoothBindedCurve', self))
        self.lineEditSmoothBindedCurve.textEdited.connect(partial(guiLib.lineEditTextEditedCallback, self.lineEditSmoothBindedCurve, 'smoothBindedCurve', self))

        self.groupBoxRecomputeWeights.clicked.connect(partial(guiLib.groupBoxClickedCallback, self.groupBoxRecomputeWeights, 'recomputeWeights', self))

        self.methodGrp.buttonClicked.connect(partial(guiLib.buttonGroupClickedCallback, self.methodGrp, 'method', self))

        self.doubleSpinBoxThreshold.valueChanged.connect(partial(guiLib.spinBoxValueChangedCallback, self.doubleSpinBoxThreshold, 'threshold', self))

        self.groupBoxSmoothWeights.clicked.connect(partial(guiLib.groupBoxClickedCallback, self.groupBoxSmoothWeights, 'smoothWeights', self))

        self.spinBoxIterations.valueChanged.connect(partial(guiLib.spinBoxValueChangedCallback, self.spinBoxIterations, 'iterations', self))

        self.pushButtonWeightCvs.clicked.connect(self.weightCvsCallback)

    @undoable
    def weightCvsCallback(self):
        """
        Callback to the cvs of a smoothBinded curve
        """
        if self.recomputeWeights:
            dynChain.weightCurveCvs(self.smoothBindedCurve, self.method, self.threshold, verbose=False)

        if self.smoothWeights:
            dynChain.smoothWeightedCurveCvs(self.smoothBindedCurve, self.iterations, verbose=False)
