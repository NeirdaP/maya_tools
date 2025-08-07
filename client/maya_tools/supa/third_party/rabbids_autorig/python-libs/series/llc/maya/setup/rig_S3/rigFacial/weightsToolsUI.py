# -*- coding: utf-8 -*-
'''
Created on 5 nov. 2015

@author: ogeorges

Module to handle the export/import of deformer weights and copy mirroring of deformers weights
'''
from functools import partial
import json
from maya import cmds
from maya.OpenMayaUI import MQtUtil
from maya.api.OpenMaya import MGlobal
from os import path

from uas.common.ui.qt_abstraction import Qt, QCoreApplication
from uas.common.ui.qt_abstraction import QWidget, QMainWindow, QButtonGroup, QDialog, QLineEdit
import shiboken2 as shiboken

from series.llc.maya.setup.rig_S3.rigFacial import matchingUI
from series.llc.maya.setup.rig_S3.rigFacial.weightsTools import Ui_WeightsTools
from series.llc.maya.setup.rig_S3.rigFacial.foundations import guiLib, blendShapeLib, dagLib, skinClusterLib, attributeLib, mathLib
from series.llc.maya.setup.rig_S3.rigFacial.foundations import weightedDeformersLib
from series.llc.maya.setup.rig_S3.rigFacial.foundations.guiLib import QtUtils
from series.llc.maya.setup.rig_S3.rigFacial.foundations.decorators import undoable


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"

class WeightsToolsUI(QWidget, Ui_WeightsTools, QtUtils):
    """
    Tool to export import deformer weights
    """
    def __init__(self, parent=None):
        """
        :param parent: The widget parent
        """
        self.parent = parent or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QWidget.__init__(self, self.parent)
        self.setupUi(self)
        if isinstance(self.parent, QMainWindow):
            self.setWindowFlags(Qt.Window)

        self.deformed = ''
        self.deformer = ''
        self.deformerType = ''
        self.filename = ''

        self.fileOperation = 'Export'

        self.pruneDeformer = False
        self.pruneThreshold = .01
        self.clearMemberShip = False

        self.roundTo = 5
        self.positionTolerance = .001
        self.mappingMethod = 'Point order'

        self.weightType = 'Base'
        self.currentTargetIndex = -1
        self.pruneSmallWeights = False
        self.pruneBelow = 0.01
        self.search = ''
        self.replace = ''
        self.matching = {}
        self.autoAddFileInfluences = True
        self.smoothWeights = False
        self.iterations = 1
        self.weightThreshold = 0.01
        self.distanceWeighted = False

        self.sourceGeometry = ''
        self.sourceDeformer = ''
        self.sourceDeformerType = ''

        self.destDeformerType = ''
        self.destGeometry = ''
        self.destDeformer = ''

        self.copyOperation = 'Copy'

        self.mirrorMode = 'YZ'
        self.mirrorInverse = False

        self.sourceWeightType = 'Base'
        self.sourceTargetIndex = -1
        self.destWeightType = 'Base'
        self.destTargetIndex = -1

        self.surfaceAssociation = 'Closet point on surface'
        self.influenceAssociation1 = 'Closest joint'
        self.influenceAssociation2 = 'None'
        self.noMirror = True
        self.normalize = False
        self.smoothSkinWeights = False
        # UI updates
        #
        self.iconsPath = path.join(path.dirname(__file__), "icons")
        res = guiLib.Ressources(self.iconsPath)
        self.setWindowIcon(res.icon('exportImportWeights'))

        self.tabWidgetWeightTools.setCurrentIndex(0)

        # self.pushButtonMatchingTool.setIcon(res.icon('matchingUI'))
        self.pushButtonMatchingTool.setIcon(res.icon('matchWarning'))
        self.tabWidgetExportImport.setTabIcon(0, res.icon('deformerWeights'))
        self.tabWidgetExportImport.setTabIcon(1, res.icon('blendShapeWeights'))
        self.tabWidgetExportImport.setTabIcon(2, res.icon('skinWeights'))
        # ButtonGroup creation
        #
        self.fileOperationGrp = QButtonGroup(self)
        self.fileOperationGrp.setObjectName('buttonGroupFileOperation')
        self.fileOperationGrp.addButton(self.radioButtonImport)
        self.fileOperationGrp.addButton(self.radioButtonExport)
        self.fileOperationGrp.setExclusive(True)

        self.mappingMethodGrp = QButtonGroup(self)
        self.mappingMethodGrp.setObjectName('buttonGroupMappingMethod')
        self.mappingMethodGrp.addButton(self.radioButtonPointOrder)
        self.mappingMethodGrp.addButton(self.radioButtonClosestComponent)
        self.mappingMethodGrp.addButton(self.radioButtonGeneralizedBarycentricCoords)
        self.mappingMethodGrp.setExclusive(True)

        self.weightTypeGrp = QButtonGroup(self)
        self.weightTypeGrp.setObjectName('buttonGroupWeightTypeGrp')
        self.weightTypeGrp.addButton(self.radioButtonBase)
        self.weightTypeGrp.addButton(self.radioButtonTargets)
        self.weightTypeGrp.setExclusive(True)

        self.sourceWeightTypeGrp = QButtonGroup(self)
        self.sourceWeightTypeGrp.setObjectName('buttonGroupSourceWeightTypeGrp')
        self.sourceWeightTypeGrp.addButton(self.radioButtonSourceBase)
        self.sourceWeightTypeGrp.addButton(self.radioButtonSourceTargets)
        self.sourceWeightTypeGrp.setExclusive(True)

        self.destWeightTypeGrp = QButtonGroup(self)
        self.destWeightTypeGrp.setObjectName('buttonGroupDestWeightTypeGrp')
        self.destWeightTypeGrp.addButton(self.radioButtonDestBase)
        self.destWeightTypeGrp.addButton(self.radioButtonDestTargets)
        self.destWeightTypeGrp.setExclusive(True)

        self.copyOperationGrp = QButtonGroup(self)
        self.copyOperationGrp.setObjectName('buttonGroupFileOperation')
        self.copyOperationGrp.addButton(self.radioButtonCopy)
        self.copyOperationGrp.addButton(self.radioButtonMirror)
        self.copyOperationGrp.setExclusive(True)

        self.mirrorModeGrp = QButtonGroup(self)
        self.mirrorModeGrp.setObjectName('buttonGroupMirrorMode')
        self.mirrorModeGrp.addButton(self.radioButtonXY)
        self.mirrorModeGrp.addButton(self.radioButtonYZ)
        self.mirrorModeGrp.addButton(self.radioButtonXZ)
        self.mirrorModeGrp.setExclusive(True)

        self.surfaceAssociationGrp = QButtonGroup(self)
        self.surfaceAssociationGrp.setObjectName('buttonGroupSurfaceAssociation')
        self.surfaceAssociationGrp.addButton(self.radioButtonSkinClosestPointOnSurface)
        self.surfaceAssociationGrp.addButton(self.radioButtonSkinRaycast)
        self.surfaceAssociationGrp.addButton(self.radioButtonSkinClosestComponent)
        self.surfaceAssociationGrp.setExclusive(True)

        # hide skinCluster copy/mirror options
        #
        self.groupBoxCopySkinWeightsOptions.setVisible(False)
        # hide import options
        #
        self.groupBoxDeformersOptions.setVisible(False)
        # hide mirror options
        #
        self.widgetMirrorOptions.setVisible(False)
        # hide copy blendShape weights options
        #
        self.groupBoxSourceBlendShapeWeights.setVisible(False)
        self.groupBoxDestBlendShapeWeights.setVisible(False)
        # hiding progressBar
        #
        self.hideProgressBar()
        # force tabWidget index
        #
        self.tabWidgetExportImport.setCurrentIndex(0)
        # Callbacks
        #
        self.tabWidgetWeightTools.currentChanged.connect(self.tabWidgetExportImportCurrentChangedCallback)

        # For the file import / export
        #
        self.pushButtonSelectGeometry.clicked.connect(partial(guiLib.selectNodeCallback, self.lineEditGeometry, 'deformed', self))
        self.lineEditGeometry.editingFinished.connect(partial(guiLib.lineEditEditingFinishedCallback, self.lineEditGeometry, 'deformed', self))

        self.pushButtonSelectDeformer.clicked.connect(self.selectDeformerCallback)
        self.lineEditDeformer.editingFinished.connect(self.selectDeformerCallback)

        self.pushButtonChooseFilename.clicked.connect(self.chooseWeightFileCallback)
        self.lineEditFilename.editingFinished.connect(partial(guiLib.lineEditEditingFinishedCallback, self.lineEditFilename, 'filename', self))

        self.fileOperationGrp.buttonClicked.connect(partial(guiLib.buttonGroupClickedCallback, self.fileOperationGrp, 'fileOperation', self))
        self.fileOperationGrp.buttonClicked.connect(self.fileOperationButtonClickedCallback)

        self.checkBoxPruneDeformer.stateChanged.connect(partial(guiLib.checkBoxStateChangedCallback, self.checkBoxPruneDeformer, 'pruneDeformer', self))
        self.checkBoxClearBeforeImport.stateChanged.connect(partial(guiLib.checkBoxStateChangedCallback, self.checkBoxClearBeforeImport, 'clearMemberShip', self))

        self.weightTypeGrp.buttonClicked.connect(partial(guiLib.buttonGroupClickedCallback, self.weightTypeGrp, 'weightType', self))
        self.comboBoxTargets.currentIndexChanged.connect(self.targetIndexChangedCallback)

        self.checkBoxPruneSmallWeights.stateChanged.connect(partial(guiLib.checkBoxStateChangedCallback, self.checkBoxPruneSmallWeights, 'pruneSmallWeights', self))
        self.doubleSpinBoxPruneBelow.valueChanged.connect(partial(guiLib.doubleSpinBoxValueChangedCallback, self.doubleSpinBoxPruneBelow, 'pruneBelow', self))

        self.lineEditSearch.editingFinished.connect(partial(guiLib.lineEditEditingFinishedCallback, self.lineEditSearch, 'search', self))
        self.lineEditReplace.editingFinished.connect(partial(guiLib.lineEditEditingFinishedCallback, self.lineEditReplace, 'replace', self))
        self.pushButtonMatchingTool.clicked.connect(self.matchingToolClickedCallback)
        self.checkBoxAutoAddInfluences.clicked.connect(partial(guiLib.checkBoxStateChangedCallback, self.checkBoxAutoAddInfluences, 'autoAddFileInfluences', self))

        self.spinBoxRoundTo.valueChanged.connect(partial(guiLib.spinBoxValueChangedCallback, self.spinBoxRoundTo, 'roundTo', self))

        self.doubleSpinBoxPositionTolerance.valueChanged.connect(partial(guiLib.doubleSpinBoxValueChangedCallback, self.doubleSpinBoxPositionTolerance, 'positionTolerance', self))

        self.mappingMethodGrp.buttonClicked.connect(partial(guiLib.buttonGroupClickedCallback, self.mappingMethodGrp, 'mappingMethod', self))

        self.groupBoxSmoothWeights.clicked.connect(partial(guiLib.groupBoxClickedCallback, self.groupBoxSmoothWeights, 'smoothWeights', self))
        self.spinBoxIterations.valueChanged.connect(partial(guiLib.spinBoxValueChangedCallback, self.spinBoxIterations, 'iterations', self))
        self.doubleSpinBoxWeightThreshold.valueChanged.connect(partial(guiLib.doubleSpinBoxValueChangedCallback, self.doubleSpinBoxWeightThreshold, 'weightThreshold', self))
        self.checkBoxDistanceWeighted.stateChanged.connect(partial(guiLib.checkBoxStateChangedCallback, self.checkBoxDistanceWeighted, 'distanceWeighted', self))

        # For the copy / mirror
        #
        self.pushButtonSelectSourceGeometry.clicked.connect(partial(guiLib.selectNodeCallback, self.lineEditSourceGeometry, 'sourceGeometry', self))
        self.lineEditSourceGeometry.editingFinished.connect(partial(guiLib.lineEditEditingFinishedCallback, self.lineEditSourceGeometry, 'sourceGeometry', self))

        self.pushButtonSelectSourceDeformer.clicked.connect(self.selectCopyDeformerCallback)
        self.lineEditSourceDeformer.editingFinished.connect(self.selectCopyDeformerCallback)

        self.pushButtonSelectDestGeometry.clicked.connect(partial(guiLib.selectNodeCallback, self.lineEditDestGeometry, 'destGeometry', self))
        self.lineEditDestGeometry.editingFinished.connect(partial(guiLib.lineEditEditingFinishedCallback, self.lineEditDestGeometry, 'destGeometry', self))

        self.pushButtonSelectDestDeformer.clicked.connect(self.selectCopyDeformerCallback)
        self.lineEditDestDeformer.editingFinished.connect(self.selectCopyDeformerCallback)

        self.sourceWeightTypeGrp.buttonClicked.connect(partial(guiLib.buttonGroupClickedCallback, self.sourceWeightTypeGrp, 'sourceWeightType', self))
        self.comboBoxSourceTargets.currentIndexChanged.connect(self.copyTargetIndexChangedCallback)
        self.destWeightTypeGrp.buttonClicked.connect(partial(guiLib.buttonGroupClickedCallback, self.destWeightTypeGrp, 'destWeightType', self))
        self.comboBoxDestTargets.currentIndexChanged.connect(self.copyTargetIndexChangedCallback)

        self.copyOperationGrp.buttonClicked.connect(partial(guiLib.buttonGroupClickedCallback, self.copyOperationGrp, 'copyOperation', self))
        self.copyOperationGrp.buttonClicked.connect(self.copyOperationButtonClickedCallback)

        self.mirrorModeGrp.buttonClicked.connect(partial(guiLib.buttonGroupClickedCallback, self.mirrorModeGrp, 'mirrorMode', self))
        self.mirrorModeGrp.buttonClicked.connect(self.mirrorAxisChangedCallback)
        self.checkBoxMirrorInverse.stateChanged.connect(self.directionChangedCallback)
        self.checkBoxMirrorInverse.stateChanged.connect(self.mirrorAxisChangedCallback)
        self.surfaceAssociationGrp.buttonClicked.connect(partial(guiLib.buttonGroupClickedCallback, self.surfaceAssociationGrp, 'surfaceAssociation', self))
        self.comboBoxInfluenceAssociation1.currentIndexChanged.connect(partial(guiLib.comboBoxIndexChangedCallback, self.comboBoxInfluenceAssociation1, 'influenceAssociation1', self))
        self.comboBoxInfluenceAssociation2.currentIndexChanged.connect(partial(guiLib.comboBoxIndexChangedCallback, self.comboBoxInfluenceAssociation2, 'influenceAssociation2', self))
        self.checkBoxNormalize.stateChanged.connect(partial(guiLib.checkBoxStateChangedCallback, self.checkBoxNormalize, 'normalize', self))
        self.checkBoxSkinSmooth.stateChanged.connect(partial(guiLib.checkBoxStateChangedCallback, self.checkBoxSkinSmooth, 'smoothSkinWeights', self))

        self.pushButtonSmooth.clicked.connect(self.smoothWeightsCallback)
        self.pushButtonImportExportWeights.clicked.connect(self.exportImportClickedCallback)

    def refreshUiHeight(self):
        """
        Refresh the height of the Ui each time widget are hidden
        """
        width = self.tabWidgetExportImport.width()
        height = self.tabWidgetExportImport.minimumSizeHint().height()
        self.tabWidgetExportImport.resize(width, height)
        QCoreApplication.processEvents()

        width = self.tabWidgetWeightTools.width()
        height = self.tabWidgetWeightTools.minimumSizeHint().height()
        self.tabWidgetWeightTools.resize(width, height)
        QCoreApplication.processEvents()

        width = self.width()
        height = self.minimumSizeHint().height()
        QCoreApplication.processEvents()
        self.resize(width, height)

    def hideProgressBar(self):
        """
        Hide the progressBar
        """
        self.progressBarExportImport.setVisible(False)
        self.refreshUiHeight()

    def tabWidgetExportImportCurrentChangedCallback(self, index):
        """
        Called each time the tab index is changed
        """
        text = self.tabWidgetWeightTools.tabText(index)
        if text == 'Import / Export':
            self.tabWidgetExportImport.setVisible(True)
            self.groupBoxCopySkinWeightsOptions.setVisible(False)
            buttonLabel = self.fileOperationGrp.checkedButton().text()
            if buttonLabel == 'Import':
                self.groupBoxDeformersOptions.setVisible(True)
            elif buttonLabel == 'Export':
                self.groupBoxDeformersOptions.setVisible(False)

            self.radioButtonPointOrder.setEnabled(True)
        elif text == 'Copy / Mirror':
            self.tabWidgetExportImport.setVisible(False)
            buttonLabel = self.copyOperationGrp.checkedButton().text()
            self.groupBoxDeformersOptions.setVisible(True)
            if self.sourceDeformerType == 'skinCluster' and self.destDeformerType == 'skinCluster':
                self.groupBoxCopySkinWeightsOptions.setVisible(True)
                self.groupBoxDeformersOptions.setVisible(False)

            if self.radioButtonMirror.isChecked():
                self.radioButtonPointOrder.setEnabled(False)
            elif self.radioButtonCopy.isChecked():
                self.radioButtonPointOrder.setEnabled(True)

        self.pushButtonImportExportWeights.setText(buttonLabel)

        self.refreshUiHeight()

    def selectDeformerCallback(self):
        """
        Callback to store the deformer
        """
        supportedDeformers = ['weightGeometryFilter', 'blendShape', 'skinCluster']

        self.deformer = ''
        self.deformerType = ''
        self.matching.clear()
        self.labelDeformerType.setText('Deformer:')

        self.comboBoxTargets.clear()
        self.lineEditTargetName.setText('')

        res = guiLib.Ressources(self.iconsPath)
        self.pushButtonMatchingTool.setIcon(res.icon('matchWarning'))

        deformerSelection = []
        if self.sender() is self.lineEditDeformer:
            if cmds.objExists(self.lineEditDeformer.text()):
                deformerSelection = cmds.ls(self.lineEditDeformer.text(), type=supportedDeformers) or []
        elif self.sender() is self.pushButtonSelectDeformer:
            deformerSelection = cmds.ls(sl=True, type=supportedDeformers) or []

        if deformerSelection:
            deformer = deformerSelection[-1]
            self.deformer = deformer
            self.deformerType = cmds.nodeType(deformer)
            self.labelDeformerType.setText(self.deformerType + ':')

        for i, deformerType in enumerate(supportedDeformers):
            if cmds.objExists(self.deformer) and cmds.objectType(self.deformer, isAType=deformerType):
                self.tabWidgetExportImport.setCurrentIndex(i)
                self.tabWidgetExportImport.widget(i).setEnabled(True)
            else:
                self.tabWidgetExportImport.widget(i).setEnabled(False)

        self.lineEditDeformer.setText(self.deformer)

        if cmds.objExists(self.deformer):
            if self.deformerType == 'blendShape':
                blendShapeNode = self.deformer
                # retreive all the targets of the deformer
                #
                if cmds.objExists(self.deformed):
                    shape = dagLib.getFirstShape(self.deformed)
                    if dagLib.isDeformable(shape):
                        inputTargetIndex = blendShapeLib.getBlendShapeInputIndex(blendShapeNode, shape)
                        if inputTargetIndex != -1:
                            inputTargetGroupPlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex)
                            inputTargetGroupIndexes = cmds.getAttr(inputTargetGroupPlug, multiIndices=True) or []
                            for inputTargetGroupIndex in inputTargetGroupIndexes:
                                self.comboBoxTargets.addItem('{0}'.format(inputTargetGroupIndex))
                        else:
                            MGlobal.displayError('[selectDeformerCallback] The supplied geometry {0} is not deformed by {1}'.format(self.deformed, self.deformer))
                    else:
                        MGlobal.displayError('[selectDeformerCallback] The supplied geometry does not exist {0}'.format(self.deformed))
                else:
                    MGlobal.displayError('[selectDeformerCallback] The supplied geometry does not exist {0}'.format(self.deformed))
        else:
            MGlobal.displayError('[selectDeformerCallback] The supplied deformer does not exist {0}'.format(self.deformer))

    def targetIndexChangedCallback(self, index):
        """
        Called each time an index is choosen for the blendShape
        """
        if cmds.objExists(self.deformer) and self.deformerType == 'blendShape':
            weightAttr = 'weight[{0}]'.format(self.comboBoxTargets.itemText(index))
            alias = blendShapeLib.getAliasAttrFromWeightAttr(self.deformer, weightAttr)

            self.currentTargetIndex = index
            self.lineEditTargetName.setText(alias)

    def chooseWeightFileCallback(self):
        """
        Call each time the user wants to choose the file to export or import
        """
        if self.fileOperation == 'Export':
            guiLib.chooseFileCallback(self.lineEditFilename, 'Weight Files (*.wght)', 'Choose weight file', 'Ok', 'filename', self, 0)
            self.matching.clear()
            res = guiLib.Ressources(self.iconsPath)
            self.pushButtonMatchingTool.setIcon(res.icon('matchWarning'))
        else:
            guiLib.chooseFileCallback(self.lineEditFilename, 'Weight Files (*.wght)', 'Choose weight file', 'Ok', 'filename', self, 1)

    def fileOperationButtonClickedCallback(self, *args):
        """
        Callback called each time the file operation mode is changed
        """
        buttonLabel = self.fileOperationGrp.checkedButton().text()
        self.pushButtonImportExportWeights.setText(buttonLabel)

        self.refreshUiHeight()

    def copyOperationButtonClickedCallback(self, *args):
        """
        Callback called each time the copy operation mode is changed
        """
        buttonLabel = self.copyOperationGrp.checkedButton().text()
        self.pushButtonImportExportWeights.setText(buttonLabel)
        self.noMirror = True
        if buttonLabel == 'Mirror':
            self.noMirror = False
            if cmds.objExists(self.sourceGeometry) and cmds.objectType(self.sourceGeometry, isType='mesh'):
                self.mappingMethod = 'Generalized barycentric coords'
                self.radioButtonGeneralizedBarycentricCoords.setChecked(True)
            else:
                self.mappingMethod = 'Closest component'
                self.radioButtonClosestComponent.setChecked(True)

        self.refreshUiHeight()

    def matchingToolClickedCallback(self):
        """
        Called when the matching tool pushButton is clecked
        """
        if self.fileOperation == 'Import':
            if cmds.objExists(self.deformer) and self.deformerType == 'skinCluster':
                if path.isfile(self.filename):
                    with open(self.filename, 'r') as jsonFile:
                        deformerWeights = json.load(jsonFile)
                        if '__class__' not in deformerWeights or deformerWeights['__class__'] != 'skinCluster':
                            MGlobal.displayError('[matchingToolClickedCallback] Unable to determine the file type')
                            return False

                        if 'influences' not in deformerWeights:
                            MGlobal.displayError('[matchingToolClickedCallback] Unable to determine the file type')
                            return False

                        self.matching.clear()
                        res = guiLib.Ressources(self.iconsPath)
                        self.pushButtonMatchingTool.setIcon(res.icon('matchWarning'))
                        sourceInfluences = deformerWeights['influences']
                        if not self.autoAddFileInfluences:
                            destinationInfluences = cmds.skinCluster(self.deformer, query=True, influence=True) or []
                        else:
                            destinationInfluences = cmds.ls(recursive=True, type='joint') or []

                        ret = matchingUI.MatchingUI(sourceNodes=sourceInfluences, destinationNodes=destinationInfluences, modal=True).exec_()
                        if ret[1] == QDialog.Accepted:
                            self.matching = ret[0]
                            self.pushButtonMatchingTool.setIcon(res.icon('matchingUI'))
                else:
                    MGlobal.displayError('[matchingToolClickedCallback] The weights file does not exist or has not been supplied')

    def selectCopyDeformerCallback(self):
        """
        Callback to store the deformer for source and mirror operation
        """
        supportedDeformers = ['weightGeometryFilter', 'blendShape', 'skinCluster']

        if self.sender() is self.lineEditSourceDeformer or self.sender() is self.pushButtonSelectSourceDeformer:
            self.sourceDeformer = ''
            self.sourceDeformerType = ''
            self.labelSourceDeformerType.setText('Deformer:')
            self.comboBoxSourceTargets.clear()
            self.lineEditSourceTargetName.setText('')
        elif self.sender() is self.lineEditDestDeformer or self.sender() is self.pushButtonSelectDestDeformer:
            self.destDeformer = ''
            self.destDeformerType = ''
            self.labelDestDeformerType.setText('Deformer:')
            self.comboBoxDestTargets.clear()
            self.lineEditDestTargetName.setText('')

        deformerSelection = []
        if isinstance(self.sender(), QLineEdit):
            if cmds.objExists(self.sender().text()):
                deformerSelection = cmds.ls(self.sender().text(), type=supportedDeformers) or []
        else:
            deformerSelection = cmds.ls(sl=True, type=supportedDeformers) or []

        deformed = ''
        deformer = ''
        comboBoxTargets = None
        groupBoxBlendShape = None
        if self.sender() is self.lineEditSourceDeformer or self.sender() is self.pushButtonSelectSourceDeformer:
            groupBoxBlendShape = self.groupBoxSourceBlendShapeWeights
        elif self.sender() is self.lineEditDestDeformer or self.sender() is self.pushButtonSelectDestDeformer:
            groupBoxBlendShape = self.groupBoxDestBlendShapeWeights

        if deformerSelection:
            deformer = deformerSelection[-1]
            if self.sender() is self.lineEditSourceDeformer or self.sender() is self.pushButtonSelectSourceDeformer:
                deformed = self.sourceGeometry
                self.sourceDeformer = deformer
                self.sourceDeformerType = cmds.nodeType(deformer)
                self.labelSourceDeformerType.setText(self.sourceDeformerType + ':')
                if cmds.objectType(self.sourceDeformer, isType='blendShape'):
                    comboBoxTargets = self.comboBoxSourceTargets

            elif self.sender() is self.lineEditDestDeformer or self.sender() is self.pushButtonSelectDestDeformer:
                deformed = self.destGeometry
                self.destDeformer = deformer
                self.destDeformerType = cmds.nodeType(deformer)
                self.labelDestDeformerType.setText(self.destDeformerType + ':')
                if cmds.objectType(self.destDeformer, isType='blendShape'):
                    comboBoxTargets = self.comboBoxDestTargets

        if self.sender() is self.lineEditSourceDeformer or self.sender() is self.pushButtonSelectSourceDeformer:
            self.lineEditSourceDeformer.setText(self.sourceDeformer)
        elif self.sender() is self.lineEditDestDeformer or self.sender() is self.pushButtonSelectDestDeformer:
            self.lineEditDestDeformer.setText(self.destDeformer)

        if cmds.objExists(deformer):
            groupBoxBlendShape.setVisible(False)
            if cmds.objectType(deformer, isType='blendShape') or cmds.objectType(deformer, isAType='weightGeometryFilter'):
                self.groupBoxDeformersOptions.setVisible(True)
                self.groupBoxCopySkinWeightsOptions.setVisible(False)

            if cmds.objectType(deformer, isType='blendShape'):
                groupBoxBlendShape.setVisible(True)
                blendShapeNode = deformer
                # retreive all the targets of the deformer
                #
                if cmds.objExists(deformed):
                    shape = dagLib.getFirstShape(deformed)
                    if dagLib.isDeformable(shape):
                        inputTargetIndex = blendShapeLib.getBlendShapeInputIndex(blendShapeNode, shape)
                        if inputTargetIndex != -1:
                            inputTargetGroupPlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex)
                            inputTargetGroupIndexes = cmds.getAttr(inputTargetGroupPlug, multiIndices=True) or []
                            for inputTargetGroupIndex in inputTargetGroupIndexes:
                                comboBoxTargets.addItem('{0}'.format(inputTargetGroupIndex))
                        else:
                            MGlobal.displayError('[selectCopyDeformerCallback] The supplied geometry {0} is not deformed by {1}'.format(deformed, deformer))
                    else:
                        MGlobal.displayError('[selectCopyDeformerCallback] The supplied geometry does not exist {0}'.format(deformed))
                else:
                    MGlobal.displayError('[selectCopyDeformerCallback] The supplied geometry does not exist {0}'.format(deformed))
            elif cmds.objectType(deformer, isType='skinCluster'):
                if self.sender() is self.lineEditSourceDeformer or self.sender() is self.pushButtonSelectSourceDeformer:
                    if self.destDeformerType == 'skinCluster':
                        self.groupBoxDeformersOptions.setVisible(False)
                        self.groupBoxCopySkinWeightsOptions.setVisible(True)
                elif self.sender() is self.lineEditDestDeformer or self.sender() is self.pushButtonSelectDestDeformer:
                    if self.sourceDeformerType == 'skinCluster':
                        self.groupBoxDeformersOptions.setVisible(False)
                        self.groupBoxCopySkinWeightsOptions.setVisible(True)

            self.refreshUiHeight()

        else:
            MGlobal.displayError('[selectCopyDeformerCallback] The supplied deformer does not exist {0}'.format(deformer))

    def mirrorAxisChangedCallback(self):
        """
        Called to update the label based on the symetry axis and the direction
        """
        labels = {'XY': ('Positive to negative (+Z to -Z)', 'Negative to positive (-Z to +Z)'), 'YZ': ('Positive to negative (+X to -X)', 'Negative to positive (-X to +X)'), 'XZ': ('Positive to negative (+Y to -Y)', 'Negative to positive (-Y to +Y)')}

        symPlane = self.mirrorModeGrp.checkedButton().text()
        self.checkBoxMirrorInverse.setText(labels[symPlane][int(self.mirrorInverse)])

    def directionChangedCallback(self, state):
        """
        Called each time the direction positive or negative is changed
        :param state: bool True + to -, False - to +
        """
        if state == 2:
            self.mirrorInverse = False
        elif state == 0:
            self.mirrorInverse = True

    def copyTargetIndexChangedCallback(self, index):
        """
        Called each time an index is choosen for the source blendShape
        """
        if self.sender() is self.comboBoxSourceTargets:
            if cmds.objExists(self.sourceDeformer) and self.sourceDeformerType == 'blendShape':
                weightAttr = 'weight[{0}]'.format(self.comboBoxSourceTargets.itemText(index))
                alias = blendShapeLib.getAliasAttrFromWeightAttr(self.sourceDeformer, weightAttr)

                self.sourceTargetIndex = index
                self.lineEditSourceTargetName.setText(alias)
        elif self.sender() is self.comboBoxDestTargets:
            if cmds.objExists(self.destDeformer) and self.destDeformerType == 'blendShape':
                weightAttr = 'weight[{0}]'.format(self.comboBoxDestTargets.itemText(index))
                alias = blendShapeLib.getAliasAttrFromWeightAttr(self.destDeformer, weightAttr)

                self.destTargetIndex = index
                self.lineEditDestTargetName.setText(alias)

    @undoable
    def smoothWeightsCallback(self):
        """
        Call each time the user click on the button smooth
        """
        geometry = ''
        deformer = ''
        currentTabText = self.tabWidgetWeightTools.tabText(self.tabWidgetWeightTools.currentIndex())
        if currentTabText == 'Import / Export':
            geometry = self.deformed
            deformer = self.deformer
        elif currentTabText == 'Copy / Mirror':
            geometry = self.destGeometry
            deformer = self.destDeformer

        if cmds.objExists(deformer):
            # Check of the compatibility between source and destination deformers
            #
            if cmds.objectType(deformer, isAType='weightGeometryFilter') or cmds.objectType(deformer, isType='blendShape') or cmds.objectType(deformer, isType='skinCluster'):
                componentsSelection = None
                pointList = cmds.filterExpand(ex=True, sm=[31, 28, 36, 47, 46]) or []
                if pointList:
                    componentsSelection = []
                    for point in pointList:
                        node = attributeLib.nodeFromPlug(point)
                        if node == self.destGeometry or node == dagLib.getFirstTransform(node):
                            componentsSelection.append(point)

                if cmds.objectType(deformer, isAType='weightGeometryFilter'):
                    weightedDeformersLib.smoothDeformerWeights(deformer, geometry, componentList=componentsSelection, distanceWeighted=self.distanceWeighted, iterations=self.iterations, threshold=self.weightThreshold, verbose=False, progressBar=self.progressBarExportImport)
                elif cmds.objectType(deformer, isType='blendShape'):
                    blendShapeLib.smoothBlendShapeWeights(deformer, geometry, componentList=componentsSelection, targetIndex=self.destTargetIndex, distanceWeighted=self.distanceWeighted, iterations=self.iterations, threshold=self.weightThreshold, verbose=False, progressBar=self.progressBarExportImport)
                elif cmds.objectType(deformer, isType='skinCluster'):
                    skinClusterLib.smoothSkinClusterWeights(deformer, geometry, componentList=componentsSelection, distanceWeighted=self.distanceWeighted, iterations=self.iterations, threshold=self.weightThreshold, verbose=False, progressBar=self.progressBarExportImport)
            else:
                MGlobal.displayError('[smoothWeightsCallback] The deformer {0} is invalid'.format(deformer))
        else:
            MGlobal.displayError('[exportImportClickedCallback] The deformer {0} does not exist'.format(deformer))

    @undoable
    def exportImportClickedCallback(self):
        """
        Call each time the button export is clicked
        """
        try:
            currentTabText = self.tabWidgetWeightTools.tabText(self.tabWidgetWeightTools.currentIndex())
            if currentTabText == 'Import / Export':
                if cmds.objExists(self.deformer):
                    componentsSelection = None
                    pointList = cmds.filterExpand(ex=True, sm=[31, 28, 36, 47, 46]) or []
                    if pointList:
                        componentsSelection = []
                        for point in pointList:
                            node = attributeLib.nodeFromPlug(point)
                            if node == self.deformed or node == dagLib.getFirstTransform(node):
                                componentsSelection.append(point)

                    if self.fileOperation == 'Export':
                        if cmds.objectType(self.deformer, isAType='weightGeometryFilter'):
                            weightedDeformersLib.saveDeformerWeights(self.deformer, self.deformed, self.filename, componentList=componentsSelection, pruneDeformer=self.pruneDeformer, pruneThreshold=self.pruneThreshold, production='LLC3', version='0.1b', progressBar=self.progressBarExportImport)
                        elif cmds.objectType(self.deformer, isType='blendShape'):
                            targetIndex = -1
                            if self.weightType == 'Targets':
                                targetIndex = self.currentTargetIndex
                            blendShapeLib.saveBlendShapeWeights(self.deformer, self.deformed, self.filename, componentList=componentsSelection, targetIndex=targetIndex, production='LLC3', version='0.1b', progressBar=self.progressBarExportImport)
                        elif cmds.objectType(self.deformer, isType='skinCluster'):
                            skinClusterLib.saveSkinClusterWeights(self.deformer, self.deformed, self.filename, componentList=componentsSelection, pruneSmallWeights=self.pruneSmallWeights, pruneBelow=self.pruneBelow, production='LLC3', version='0.1b', progressBar=self.progressBarExportImport)
                    else:
                        if cmds.objectType(self.deformer, isAType='weightGeometryFilter'):
                            weightedDeformersLib.loadDeformerWeights(self.deformer, self.deformed, self.filename, componentList=componentsSelection, cleanMemberShip=self.clearMemberShip, roundTo=self.roundTo, method=self.mappingMethod, tolerance=self.positionTolerance, verbose=False, progressBar=self.progressBarExportImport)
                            if self.smoothWeights:
                                weightedDeformersLib.smoothDeformerWeights(self.deformer, self.deformed, componentList=componentsSelection, distanceWeighted=self.distanceWeighted, iterations=self.iterations, verbose=False, progressBar=self.progressBarExportImport)
                        elif cmds.objectType(self.deformer, isType='blendShape'):
                            targetIndex = -1
                            if self.weightType == 'Targets':
                                targetIndex = self.currentTargetIndex
                            blendShapeLib.loadBlendShapeWeights(self.deformer, self.deformed, self.filename, componentList=componentsSelection, targetIndex=targetIndex, roundTo=self.roundTo, method=self.mappingMethod, tolerance=self.positionTolerance, verbose=False, progressBar=self.progressBarExportImport)
                        elif cmds.objectType(self.deformer, isType='skinCluster'):
                            skinClusterLib.loadSkinClusterWeights(self.deformer, self.deformed, self.filename, componentList=componentsSelection, search=self.search, replace=self.replace, matching=self.matching, autoAddInfluences=self.autoAddFileInfluences, roundTo=self.roundTo, method=self.mappingMethod, tolerance=self.positionTolerance, verbose=False, progressBar=self.progressBarExportImport)
                            if self.smoothWeights:
                                skinClusterLib.smoothSkinClusterWeights(self.deformer, self.deformed, componentList=componentsSelection, distanceWeighted=self.distanceWeighted, iterations=self.iterations, verbose=False, progressBar=self.progressBarExportImport)
                else:
                    MGlobal.displayError('[exportImportClickedCallback] The deformer does not exist')
            elif currentTabText == 'Copy / Mirror':
                if cmds.objExists(self.sourceDeformer) and cmds.objExists(self.destDeformer):
                    # Check of the compatibility between source and destination deformers
                    #
                    if ((cmds.objectType(self.sourceDeformer, isAType='weightGeometryFilter') and (cmds.objectType(self.destDeformer, isAType='weightGeometryFilter') or cmds.objectType(self.destDeformer, isType='blendShape'))) or
                       (cmds.objectType(self.sourceDeformer, isType='blendShape') and (cmds.objectType(self.destDeformer, isType='blendShape') or cmds.objectType(self.destDeformer, isAType='weightGeometryFilter'))) or
                       (cmds.objectType(self.sourceDeformer, isType='skinCluster') and cmds.objectType(self.destDeformer, isType='skinCluster'))):

                        # Creation of the component list
                        #
                        componentsSelection = None
                        pointList = cmds.filterExpand(ex=True, sm=[31, 28, 36, 47, 46]) or []
                        if pointList:
                            componentsSelection = []
                            for point in pointList:
                                node = attributeLib.nodeFromPlug(point)
                                if node == self.destGeometry or node == dagLib.getFirstTransform(node):
                                    componentsSelection.append(point)

                        if cmds.objectType(self.sourceDeformer, isAType='weightGeometryFilter') and cmds.objectType(self.destDeformer, isAType='weightGeometryFilter'):
                            weightedDeformersLib.copyDeformerWeights(self.sourceGeometry, self.sourceDeformer, self.destGeometry, self.destDeformer,
                                                                     componentList=componentsSelection, method=self.mappingMethod, tolerance=self.positionTolerance,
                                                                     noMirror=self.noMirror, mirrorMode=self.mirrorMode, mirrorInverse=self.mirrorInverse,
                                                                     verbose=False, progressBar=self.progressBarExportImport)
                            if self.smoothWeights:
                                weightedDeformersLib.smoothDeformerWeights(self.destDeformer, self.destGeometry, componentList=componentsSelection, distanceWeighted=self.distanceWeighted, iterations=self.iterations, threshold=self.weightThreshold, verbose=False, progressBar=self.progressBarExportImport)
                        elif cmds.objectType(self.sourceDeformer, isAType='skinCluster') and cmds.objectType(self.destDeformer, isAType='skinCluster'):
                            skinClusterLib.copySkinClusterWeights(self.sourceDeformer, self.destDeformer, surfaceAssociation=self.surfaceAssociation, smooth=self.smoothSkinWeights, normalize=self.normalize, noMirror=self.noMirror, mirrorInverse=self.mirrorInverse, mirrorMode=self.mirrorMode, influenceAssociations=(self.influenceAssociation1, self.influenceAssociation2))
                        elif cmds.objectType(self.sourceDeformer, isType='blendShape') and cmds.objectType(self.destDeformer, isType='blendShape'):
                            if self.sourceWeightType == 'Base':
                                self.sourceTargetIndex = -1
                            if self.destWeightType == 'Base':
                                self.destTargetIndex = -1
                            blendShapeLib.copyBlendShapeWeights(self.sourceGeometry, self.sourceDeformer, self.destGeometry, self.destDeformer, componentList=componentsSelection, sourceTargetIndex=self.sourceTargetIndex, destinationTargetIndex=self.destTargetIndex, method=self.mappingMethod, smooth=self.smoothWeights, tolerance=self.positionTolerance,
                                                                noMirror=self.noMirror, mirrorMode=self.mirrorMode, mirrorInverse=self.mirrorInverse,
                                                                verbose=False, progressBar=self.progressBarExportImport)
                            if self.smoothWeights:
                                blendShapeLib.smoothBlendShapeWeights(self.destDeformer, self.destGeometry, componentList=componentsSelection, targetIndex=self.destTargetIndex, distanceWeighted=self.distanceWeighted, iterations=self.iterations, threshold=self.weightThreshold, verbose=False, progressBar=self.progressBarExportImport)
                        else:
                            raise NotImplementedError('[exportImportClickedCallback] The copy between weightGeometryFilter and blendShape is not yet implemented')
                    else:
                        MGlobal.displayError('[exportImportClickedCallback] The source deformer {0} ({1}) and destination deformer {2} ({3}) are not compatible'.format(self.sourceDeformer, self.sourceDeformerType, self.destDeformer, self.destDeformerType))
                else:
                    MGlobal.displayError('[exportImportClickedCallback] The source and /or destination deformer does not exist')

        except:
            raise
        finally:
            self.hideProgressBar()


