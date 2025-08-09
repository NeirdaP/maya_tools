# -*- coding: utf-8 -*-
'''
Created on 14 janvier 2016

@author: ogeorges
'''
from functools import partial
from maya import cmds
from maya.OpenMayaUI import MQtUtil
from maya.api.OpenMaya import MGlobal
from os import path

from uas.common.ui.qt_abstraction import Qt, QCoreApplication
from uas.common.ui.qt_abstraction import QMainWindow, QFrame, QButtonGroup
import shiboken2 as shiboken

from curveInTube import Ui_CurveInTube
from foundations import guiLib, curveLib
from foundations.decorators import undoable
from foundations.guiLib import QtUtils


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2015 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class CurveInTubeUI(QFrame, Ui_CurveInTube, QtUtils):
    """Class to handle the Ui of the curve in tube tool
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
        self.curveName = 'nurbsCurve#'
        self.rebuild = False
        self.parameterRange = '0 to 1'
        self.numSpans = 4
        self.degree = '3 Cubic'
        self.keepHistory = True
        # UI updates
        #
        self.iconsPath = path.join(path.dirname(__file__), "icons")
        res = guiLib.Ressources(self.iconsPath)
        self.setWindowIcon(res.icon('curveInTube'))
        # Creation of QGroupBox to manipulate radioButtons easily
        #
        self.parameterRangeGrp = QButtonGroup(self)
        self.parameterRangeGrp.addButton(self.radioButton0To1)
        self.parameterRangeGrp.addButton(self.radioButtonKeep)
        self.parameterRangeGrp.addButton(self.radioButton0ToSpans)
        self.parameterRangeGrp.setExclusive(True)
        self.parameterRangeGrp.setObjectName('buttonGroupParameterRange')

        self.radioButton0To1.setChecked(True)

        self.degreeGrp = QButtonGroup(self)
        self.degreeGrp.addButton(self.radioButtonDegree1)
        self.degreeGrp.addButton(self.radioButtonDegree2)
        self.degreeGrp.addButton(self.radioButtonDegree3)
        self.degreeGrp.addButton(self.radioButtonDegree5)
        self.degreeGrp.addButton(self.radioButtonDegree7)
        self.degreeGrp.setExclusive(True)
        self.degreeGrp.setObjectName('buttonGroupDegree')

        self.radioButtonDegree3.setChecked(True)
        # callbacks
        #
        self.lineEditCurveName.editingFinished.connect(partial(
            guiLib.lineEditEditingFinishedCallback, self.lineEditCurveName, 'curveName', self))
        self.lineEditCurveName.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditCurveName, 'curveName', self))
        self.lineEditCurveName.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditCurveName, 'curveName', self))

        self.groupBoxRebuild.clicked.connect(partial(
            guiLib.groupBoxClickedCallback, self.groupBoxRebuild, 'rebuild', self))
        self.parameterRangeGrp.buttonClicked.connect(partial(
            guiLib.buttonGroupClickedCallback, self.parameterRangeGrp, 'parameterRange', self))
        self.spinBoxNumSpans.valueChanged.connect(partial(
            guiLib.spinBoxValueChangedCallback, self.spinBoxNumSpans, 'numSpans', self))
        self.degreeGrp.buttonClicked.connect(partial(
            guiLib.buttonGroupClickedCallback, self.degreeGrp, 'degree', self))

        self.checkBoxKeepHistory.clicked.connect(partial(
            guiLib.checkBoxStateChangedCallback, self.checkBoxKeepHistory, 'keepHistory', self))

        self.pushButtonCreate.clicked.connect(self.createCurveInTubeCallback)

        self.refreshUi()

    def refreshUi(self):
        """
        Refresh the height of the Ui
        """
        width = self.width()
        height = self.minimumSizeHint().height()
        QCoreApplication.processEvents()
        self.resize(width, height)

    @undoable
    def createCurveInTubeCallback(self):
        """
        Create the curve in tube
        """
        meshVtxBorder = cmds.filterExpand(ex=True, sm=31) or None  # filter only the polygon vertices
        if meshVtxBorder:
            parameterRanges = {'0 to 1': 0, 'Keep': 1, '0 to #Spans': 2}
            degrees = {'1 Linear': 1, '2': 2, '3 Cubic': 3, '5': 5, '7': 7}
            curveLib.createCurveInVolume(meshVtxBorder, name=self.curveName, degree=degrees[self.degree], rebuild=self.rebuild, spans=self.numSpans, parameterRange=parameterRanges[self.parameterRange], keepHistory=self.keepHistory)
        else:
            MGlobal.displayError('[createCurveInTubeCallback] Invalid component selection, you must select polygon vertices')




















