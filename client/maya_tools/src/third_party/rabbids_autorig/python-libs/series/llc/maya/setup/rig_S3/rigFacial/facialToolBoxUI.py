# -*- coding: utf-8 -*-
'''
Created on 4 dec. 2014

@author: ogeorges
'''

from functools import partial
import math
from maya.OpenMaya import MCommandMessage, MMessage

from uas.common.ui.qt_abstraction import Qt, QSize, QRegExp
from uas.common.ui.qt_abstraction import QMainWindow, QDoubleSpinBox, \
    QTreeWidgetItem, QFrame, QTreeWidget, QCursor, QMenu, QTreeWidgetItemIterator, \
    QButtonGroup, QAbstractItemView, QSlider, QProgressBar, QIntValidator, QRegExpValidator
from uas.common.ui.qt_abstraction import QToolButton, QAction, QTabWidget, QLineEdit, QSplitter
#import shiboken

import maya.cmds as cmds
import maya.mel as mel
import os.path as path

import shapeTools, facialTools
from bsSliderItem import Ui_frameBsItem
from facialToolBox import Ui_FacialToolBox
from foundations import nameLib, blendShapeLib, attributeLib, dagLib, dgLib, meshLib, mathLib
from foundations.decorators import undoable
from foundations.guiLib import Ressources, QtUtils
from paintBlendShapeWeightsTool import Ui_FramePaintBlendShapeWeightsTool

__refactor_date__ = 20180616
__refactor_author__ = "Juline"

if __name__ == "__main__":
    import pysideuic
    pysideuic.compileUi(open(path.join(path.dirname(__file__),
                                       "ui/facialToolBox.ui")), open(path.join(path.dirname(__file__),
                                                                               "facialToolBox.py"), 'w'))
    pysideuic.compileUi(open(path.join(path.dirname(__file__),
                                       "ui/bsSliderItem.ui")), open(path.join(path.dirname(__file__),
                                                                              "bsSliderItem.py"), 'w'))
    pysideuic.compileUi(open(path.join(path.dirname(__file__),
                                       "ui/paintBlendShapeWeightsTool.ui")), open(path.join(path.dirname(__file__),
                                                                                            "paintBlendShapeWeightsTool.py"), 'w'))


class FacialToolBoxUI(QMainWindow, Ui_FacialToolBox, QtUtils):
    def __init__(self, parent=None):
        parent = parent #or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        # widget.__init__(self, parent)
        QMainWindow.__init__(self, parent)
        self.setupUi(self)
        # UI update
        #
        self.iconsPath = path.join(path.dirname(__file__), "icons")
        # print self.iconsPath

        res = Ressources(self.iconsPath)
        size = QSize(12, 12)
        self.pushButtonRefreshSourceBlendShape.setIcon(res.icon('refreshDisable'))
        self.pushButtonRefreshSourceBlendShape.setIconSize(size)
        self.pushButtonRefreshSourceBlendShape.setEnabled(False)
        self.pushButtonRefreshDestinationBlendShape.setIcon(res.icon('refreshDisable'))
        self.pushButtonRefreshDestinationBlendShape.setIconSize(size)
        self.pushButtonRefreshDestinationBlendShape.setEnabled(False)
        self.pushButtonCleanSliders.setIcon(res.icon('clean'))

        self.setWindowIcon(res.icon('facialToolBox'))

        # reset the progressBar
        #
        self.progressBarBlendShapeOperations.reset()
        self.progressBarBlendShapeOperations.setFormat('%p%')
        self.progressBarBlendShapeOperations.setTextVisible(True)
        self.progressBarBlendShapeOperations.setVisible(False)

        # variables
        #
        self.treeWidgetSourceTargetsSelectionMode = self.treeWidgetSourceTargets.selectionMode()
        self.spins = {}
        self.sliders = []
        self.mirrorMap = {}
        self.clipboard = []
        self.sourceBaseMesh = None
        self.destBaseMesh = None
        self.indexMatchingMap = {}
        self.vtxSelection = []
        self.paintBlendShapeWeightsTool = None
        # Add contextMenu to treeWidgetSourceTargets
        #
        self.treeWidgetSourceTargets.setContextMenuPolicy(Qt.CustomContextMenu)
        self.treeWidgetSourceTargets.customContextMenuRequested.connect(self.menuContextTreeWidgetSourceTargets)

        # Add contextMenu to treeWidgetDestinationTargets
        #
        self.treeWidgetDestinationTargets.setContextMenuPolicy(Qt.CustomContextMenu)
        self.treeWidgetDestinationTargets.customContextMenuRequested.connect(self.menuContextTreeWidgetDestinationTargets)

        # Fill the UI with the default values or stored optionVar
        #
        self.isOptionVarExistsForWidget(self.lineEditModelScene)
        self.isOptionVarExistsForWidget(self.lineEditHeadGroup)
        self.isOptionVarExistsForWidget(self.checkBoxFixGeometry)

        self.isOptionVarExistsForWidget(self.lineEditFacialSeparationFile)

        self.isOptionVarExistsForWidget(self.lineEditBuildScene)
        self.isOptionVarExistsForWidget(self.lineEditTrgtHeadGroup)
        self.isOptionVarExistsForWidget(self.lineEditHeadObject)
        self.isOptionVarExistsForWidget(self.lineEditBodyObject)
        self.isOptionVarExistsForWidget(self.lineEditTargetsGroupBaseName)

        self.isOptionVarExistsForWidget(self.checkBoxRemoveReference)
        self.isOptionVarExistsForWidget(self.checkBoxCombineItems)

        self.isOptionVarExistsForWidget(self.lineEditWrapperObject)

        self.isOptionVarExistsForWidget(self.lineEditNamespaceTargets)
        self.isOptionVarExistsForWidget(self.lineEditTargetsGroupName)
        self.isOptionVarExistsForWidget(self.lineEditTargetScene)
        self.isOptionVarExistsForWidget(self.lineEditSepHeadObject)
        self.isOptionVarExistsForWidget(self.lineEditSepObject)
        self.isOptionVarExistsForWidget(self.lineEditSepTargetGroup)
        self.isOptionVarExistsForWidget(self.lineEditSeparationGroupBaseName)

        self.isOptionVarExistsForWidget(self.lineEditSeparationScene)
        self.isOptionVarExistsForWidget(self.lineEditNeutralObject)
        self.isOptionVarExistsForWidget(self.lineEditTargetsBaseName)

        self.isOptionVarExistsForWidget(self.checkBoxForceGroup)

        # blendShape tab init
        #
        self.isOptionVarExistsForWidget(self.doubleSpinBoxPositionTolerance)
        self.isOptionVarExistsForWidget(self.comboBoxMirrorMapAxe)

        self.isOptionVarExistsForWidget(self.checkBoxAutoExpand)

        self.isOptionVarExistsForWidget(self.checkBoxTopology)
        self.isOptionVarExistsForWidget(self.checkBoxAddToBlendShape)

        self.isOptionVarExistsForWidget(self.comboBoxDeformationOrder)

        self.isOptionVarExistsForWidget(self.checkBoxForceGeneration)
        self.isOptionVarExistsForWidget(self.checkBoxForceConnection)
        self.isOptionVarExistsForWidget(self.checkBoxForceUnlock)

        self.isOptionVarExistsForWidget(self.checkBoxDeleteShapes)

        self.isOptionVarExistsForWidget(self.checkBoxAddInBetween)

        self.isOptionVarExistsForWidget(self.doubleSpinBoxInbetweenWeight)

        self.isOptionVarExistsForWidget(self.checkBoxRemoveInbetweenAsWell)

        self.isOptionVarExistsForWidget(self.checkBoxMirrorFlipAsNewShape)

        self.isOptionVarExistsForWidget(self.checkBoxDuplicateBaseShape)

        self.isOptionVarExistsForWidget(self.doubleSpinBoxMovedTolerance)

        self.isOptionVarExistsForWidget(self.doubleSpinBoxSelectionThreshold)
        self.isOptionVarExistsForWidget(self.checkBoxSelectionInverse)

        self.isOptionVarExistsForWidget(self.checkBoxReRange)

        self.isOptionVarExistsForWidget(self.doubleSpinBoxNorm)
        self.isOptionVarExistsForWidget(self.checkBoxNormBelow)
        self.isOptionVarExistsForWidget(self.checkBoxNormAbove)

        self.isOptionVarExistsForWidget(self.doubleSpinBoxPruneThreshold)
        self.isOptionVarExistsForWidget(self.doubleSpinBoxWeightValue)

        self.selectionBasedEnabler(self.treeWidgetSourceTargets)

        # facial rig part
        #
        self.isOptionVarExistsForWidget(self.lineEditFacialTemplate)
        self.isOptionVarExistsForWidget(self.lineEditShapeScene)
        self.isOptionVarExistsForWidget(self.lineEditFacialGroups)
        self.isOptionVarExistsForWidget(self.lineEditFacePanel)

        self.isOptionVarExistsForWidget(self.lineEditLinkerName)

        self.isOptionVarExistsForWidget(self.lineEditFacialDescriptionFile)
        self.isOptionVarExistsForWidget(self.lineEditChannelsNode)

        self.isOptionVarExistsForWidget(self.lineEditLookNode)
        self.isOptionVarExistsForWidget(self.lineEditEyeControlBaseName)

        self.isOptionVarExistsForWidget(self.lineEditPoseNode)
        self.isOptionVarExistsForWidget(self.lineEditEyeToonBaseName)
        self.isOptionVarExistsForWidget(self.lineEditEyeToonLocations)


        self.isOptionVarExistsForWidget(self.lineEditEyeLidBaseName)

        self.isOptionVarExistsForWidget(self.lineEditEyeBallGroupBaseName)
        self.isOptionVarExistsForWidget(self.lineEditEyeBallMeshBaseName)
        self.isOptionVarExistsForWidget(self.lineEditSpecularMeshBaseName)
        self.isOptionVarExistsForWidget(self.lineEditSpecularControlBaseName)

        # Create the tab callback
        #

        # create the action in the menu mode based on the tabs names
        #
        self.removedTabs = {}
        self.actions = []

        tabCount = self.tabWidget.count()
        for index in range(tabCount):
            tabText = self.tabWidget.tabText(index)
            action = QAction(tabText, self.menuModes)
            action.setObjectName(tabText + 'Action')
            self.menuModes.addAction(action)
            self.actions.append(action)
            action.setCheckable(True)
            action.triggered.connect(partial(self.saveActionCheckState, self.actions[-1]))
            action.triggered.connect(partial(self.closeOpenTabCallback, action, index))
            self.restoreActionCheckState(action, default=True)

        # restore the state of the UI tabs
        #
        for a in self.actions:
            if not a.isChecked():
                text = a.text()
                for index in range(self.tabWidget.count()):
                    tabText = self.tabWidget.tabText(index)
                    if tabText == text:
                        self.closeOpenTabCallback(a, index)
                        break

        self.tabWidget.currentChanged.connect(partial(self.tabChangedCallback, self.tabWidget))
        self.restoreTabWidgetIndex(self.tabWidget)

        self.tabWidget.tabCloseRequested.connect(partial(self.closeOpenTabCallback, self.tabWidget))

        self.tabWidgetBlendShapes.currentChanged.connect(partial(self.tabChangedCallback, self.tabWidgetBlendShapes))
        self.restoreTabWidgetIndex(self.tabWidgetBlendShapes)

        # Create the frame callback
        #
        # for the facial separation
        #
        self.toolButtonPrepareModel.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonPrepareModel, self.framePrepareModel))
        self.collapseState(self.toolButtonPrepareModel, self.framePrepareModel)

        self.toolButtonSeparationProcess.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonSeparationProcess, self.frameSeparationProcess))
        self.collapseState(self.toolButtonSeparationProcess, self.frameSeparationProcess)

        self.toolButtonTargetsScene.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonTargetsScene, self.frameTargetsScene))
        self.collapseState(self.toolButtonTargetsScene, self.frameTargetsScene)

        self.toolButtonAdditionnalItems.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonAdditionnalItems, self.frameAdditionnalItems))
        self.setCollapseState(self.toolButtonAdditionnalItems, self.frameAdditionnalItems, state=True, direction='horizontal')

        self.toolButtonSeparationScene.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonSeparationScene, self.frameSeparationscene))
        self.collapseState(self.toolButtonSeparationScene, self.frameSeparationscene)

        self.toolButtonAdditionnalObjects.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonAdditionnalObjects, self.frameAdditionnalObjects))
        self.setCollapseState(self.toolButtonAdditionnalObjects, self.frameAdditionnalObjects, state=True, direction='horizontal')

        self.toolButtonWrapping.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonWrapping, self.frameWrapping))
        self.setCollapseState(self.toolButtonWrapping, self.frameWrapping, True)

        self.toolButtonSeparation.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonSeparation, self.frameSeparation))
        self.collapseState(self.toolButtonSeparation, self.frameSeparation)

        self.toolButtonBaseObjects.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonBaseObjects, self.frameBaseObjects))
        self.collapseState(self.toolButtonBaseObjects, self.frameBaseObjects)

        # for the blendShape tools
        #
        self.splitterBlendShapes.splitterMoved.connect(partial(self.blendShapeSplitterMovedCallback, self.toolButtonBlendShapes, self.frameBlendShapes))
        self.splitterBlendShapes.splitterMoved.connect(partial(self.blendShapeSplitterMovedCallback, self.toolButtonSliders, self.frameSliders))
        # self.splitterBlendShapes.splitterMoved.connect(partial(self.blendShapeSplitterMovedCallback, self.toolButtonBlendShapesTools, self.frameBlendShapesTools))
        # self.splitterBlendShapes.splitterMoved.connect(partial(self.splitterMovedCallBack, self.splitterBlendShapes))

        self.splitterBlendShapeTools.splitterMoved.connect(partial(self.blendShapeSplitterMovedCallback, self.toolButtonBlendShapes, self.frameBlendShapes))
        self.splitterBlendShapeTools.splitterMoved.connect(partial(self.blendShapeSplitterMovedCallback, self.toolButtonSliders, self.frameSliders))
        # self.splitterBlendShapeTools.splitterMoved.connect(partial(self.blendShapeSplitterMovedCallback, self.toolButtonBlendShapesTools, self.frameBlendShapesTools))
        # self.splitterBlendShapeTools.splitterMoved.connect(partial(self.splitterMovedCallBack, self.splitterBlendShapes))

        self.toolButtonBlendShapes.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonBlendShapes, self.frameBlendShapes))
        self.collapseState(self.toolButtonBlendShapes, self.frameBlendShapes)
        self.toolButtonBlendShapes.clicked.connect(partial(self.refreshBlendShapeSplitters, self.toolButtonBlendShapes, self.frameBlendShapes, self.splitterBlendShapes, 1))

        self.toolButtonShowDestBlendShape.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonShowDestBlendShape, self.frameDestinationBlendShape, 'vertical'))
        self.setCollapseState(self.toolButtonShowDestBlendShape, self.frameDestinationBlendShape, True, 'vertical')

        self.toolButtonSliders.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonSliders, self.frameSliders))
        self.setCollapseState(self.toolButtonSliders, self.frameSliders, True)
        self.toolButtonSliders.clicked.connect(partial(self.refreshBlendShapeSplitters, self.toolButtonSliders, self.frameSliders, self.splitterBlendShapeTools, 1))

        self.toolButtonBlendShapesTools.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonBlendShapesTools, self.frameBlendShapesTools))
        self.collapseState(self.toolButtonBlendShapesTools, self.frameBlendShapesTools)
        # self.toolButtonBlendShapesTools.clicked.connect(partial(self.refreshBlendShapeSplitters, self.toolButtonBlendShapesTools, self.frameBlendShapesTools, self.splitterBlendShapeTools, 2))

        # self.restoreSplitterPos(self.splitterBlendShapes)
        # self.restoreSplitterPos(self.splitterBlendShapeTools)
        # for the facial rig
        #
        self.toolButtonFacialRigScenes.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonFacialRigScenes, self.frameFacialRigScenes))
        self.collapseState(self.toolButtonFacialRigScenes, self.frameFacialRigScenes)

        self.toolButtonBlendShapeLink.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonBlendShapeLink, self.frameBlendShapeLink))
        self.collapseState(self.toolButtonBlendShapeLink, self.frameBlendShapeLink)

        self.toolButtonFacialRigTools.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonFacialRigTools, self.frameFacialRigTools))
        self.collapseState(self.toolButtonFacialRigTools, self.frameFacialRigTools)

        self.toolButtonFaceConnection.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonFaceConnection, self.frameFaceConnection))
        self.collapseState(self.toolButtonFaceConnection, self.frameFaceConnection)

        self.toolButtonEyesTools.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonEyesTools, self.frameEyesTools))
        self.collapseState(self.toolButtonEyesTools, self.frameEyesTools)

        # Create the facial Shape Tools callbacks
        #
        # Prepare Model Part
        #
        self.pushButtonLoadModelScene.clicked.connect(partial(self.loadSceneCallback, namespace='', lineEdit=self.lineEditModelScene, mode='open'))
        self.lineEditModelScene.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditModelScene))

        self.pushButtonSelectGeoHead.clicked.connect(partial(self.selectObjectCallback, self.lineEditHeadGroup))
        self.lineEditHeadGroup.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditHeadGroup))

        self.checkBoxFixGeometry.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxFixGeometry))
        self.pushButtonGenerateHead.clicked.connect(self.generateHeadCallback)

        # Separation process
        #
        self.pushButtonChooseFacialSeparationFile.clicked.connect(partial(self.chooseFileCallback, self.lineEditFacialSeparationFile, '*.json', 'Choose separation file'))
        self.lineEditFacialSeparationFile.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditFacialSeparationFile))
        # targets Scene Part
        #
        # self.pushButtonReferenceBuildScene.clicked.connect(partial(self.loadSceneCallback, namespace='build', lineEdit=self.lineEditBuildScene, mode='reference'))
        self.lineEditNamespaceBuild.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditNamespaceBuild))
        self.lineEditBuildGroupName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditBuildGroupName))

        self.pushButtonReferenceBuildScene.clicked.connect(partial(self.importSceneCallback, self.lineEditBuildScene, self.lineEditNamespaceBuild, mode='reference', groupReference=True, lineEditGroupName=self.lineEditBuildGroupName, newScene=True))

        self.pushButtonSelectTrgtHeadGroup.clicked.connect(partial(self.selectObjectCallback, self.lineEditTrgtHeadGroup))
        self.lineEditTrgtHeadGroup.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditTrgtHeadGroup))

        self.pushButtonSelectHeadObject.clicked.connect(partial(self.selectObjectCallback, self.lineEditHeadObject))
        self.lineEditHeadObject.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditHeadObject))
        self.pushButtonSelectBodyObject.clicked.connect(partial(self.selectObjectCallback, self.lineEditBodyObject))
        self.lineEditBodyObject.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditBodyObject))
        self.lineEditTargetsGroupBaseName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditTargetsGroupBaseName))

        self.pushButtonAddItems.clicked.connect(partial(self.addObjectsToListWidgetCallback, self.listWidgetItems))
        self.pushButtonRemoveItems.clicked.connect(partial(self.removeObjectFromListWidgetCallback, self.listWidgetItems))

        self.checkBoxCombineItems.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxCombineItems))
        self.checkBoxRemoveReference.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxRemoveReference))
        self.pushButtonCreateTargetsScene.clicked.connect(self.generateTargetSceneCallback)

        self.pushButtonSelectWrapperObject.clicked.connect(partial(self.selectObjectCallback, self.lineEditWrapperObject))
        self.lineEditWrapperObject.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditWrapperObject))
        self.pushButtonAddParts.clicked.connect(partial(self.addObjectsToListWidgetCallback, self.listWidgetWrappedParts))
        self.pushButtonRemoveParts.clicked.connect(partial(self.removeObjectFromListWidgetCallback, self.listWidgetWrappedParts))
        self.pushButtonLocallyWrapParts.clicked.connect(self.locallyWrapPartsCallback)
        # separation scene part
        #
        self.lineEditNamespaceTargets.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditNamespaceTargets))
        self.lineEditTargetsGroupName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditTargetsGroupName))
        # self.pushButtonReferenceTargetScene.clicked.connect(partial(self.loadSceneCallback, namespace='trgts', lineEdit=self.lineEditTargetScene, mode='reference', groupReference=True, groupName='SHAPES'))
        self.pushButtonReferenceTargetScene.clicked.connect(partial(self.importSceneCallback, self.lineEditTargetScene, self.lineEditNamespaceTargets, mode='reference', groupReference=True, lineEditGroupName=self.lineEditTargetsGroupName, newScene=True))
        self.pushButtonSelectSepHeadObject.clicked.connect(partial(self.selectObjectCallback, self.lineEditSepHeadObject))
        self.lineEditSepHeadObject.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditSepHeadObject))
        self.pushButtonSelectSepObject.clicked.connect(partial(self.selectObjectCallback, self.lineEditSepObject))
        self.lineEditSepObject.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditSepObject))
        self.pushButtonSelectSepTargetGroup.clicked.connect(partial(self.selectObjectCallback, self.lineEditSepTargetGroup))
        self.lineEditSepTargetGroup.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditSepTargetGroup))
        self.lineEditSeparationGroupBaseName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditSeparationGroupBaseName))
        self.pushButtonAddOtherObjects.clicked.connect(partial(self.addObjectsToListWidgetCallback, self.listWidgetOtherObjects))
        self.pushButtonRemoveOtherObjects.clicked.connect(partial(self.removeObjectFromListWidgetCallback, self.listWidgetOtherObjects))
        self.pushButtonCreateSeparation.clicked.connect(self.generateSeparationSceneCallback)
        # separation part
        #
        self.pushButtonLoadSeparationScene.clicked.connect(partial(self.loadSceneCallback, namespace='', lineEdit=self.lineEditSeparationScene, mode='open'))
        self.pushButtonSelectNeutralObject.clicked.connect(partial(self.selectObjectCallback, self.lineEditNeutralObject))
        self.lineEditNeutralObject.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditNeutralObject))
        self.lineEditTargetsBaseName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditTargetsBaseName))

        self.pushButtonAddBaseObjects.clicked.connect(partial(self.addBaseObjectsToTreeWidget, self.treeWidgetBaseObjects))
        self.pushButtonRemoveBaseObjects.clicked.connect(partial(self.removeBaseObjectsToTreeWidget, self.treeWidgetBaseObjects))

        self.checkBoxForceGroup.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxForceGroup))

        self.pushButtonSeparate.clicked.connect(self.generateSeparationCallback)
        # Create the blendShape Tools callbacks
        #
        self.pushButtonSelectBlendShapeSource.clicked.connect(partial(self.selectBlendShapeCallback, self.lineEditBlendShapeSource, self.treeWidgetSourceTargets, self.pushButtonRefreshSourceBlendShape))
        self.pushButtonSelectBlendShapeDestination.clicked.connect(partial(self.selectBlendShapeCallback, self.lineEditBlendShapeDestination, self.treeWidgetDestinationTargets, self.pushButtonRefreshDestinationBlendShape))

        self.pushButtonRefreshSourceBlendShape.clicked.connect(partial(self.refreshBlendShapeCallback, self.lineEditBlendShapeSource, self.treeWidgetSourceTargets, self.pushButtonRefreshSourceBlendShape))
        self.pushButtonRefreshDestinationBlendShape.clicked.connect(partial(self.refreshBlendShapeCallback, self.lineEditBlendShapeDestination, self.treeWidgetDestinationTargets, self.pushButtonRefreshDestinationBlendShape))

        self.treeWidgetSourceTargets.itemClicked.connect(self.treeWidgetItemClickedCallback)
        self.treeWidgetSourceTargets.itemSelectionChanged.connect(partial(self.treeWidgetItemSelectionChangedCallback, self.treeWidgetSourceTargets))

        self.treeWidgetDestinationTargets.itemClicked.connect(self.treeWidgetDestinationItemClickedCallback)

        self.treeWidgetSourceTargets.itemExpanded.connect(self.keyExpandItemHierarchy)
        self.treeWidgetSourceTargets.itemCollapsed.connect(self.keyCollapseItemHierarchy)

        self.treeWidgetDestinationTargets.itemExpanded.connect(self.keyExpandItemHierarchy)
        self.treeWidgetDestinationTargets.itemCollapsed.connect(self.keyCollapseItemHierarchy)

        # Options for the mirror Map
        #
        self.pushButtonBuildMirrorMap.clicked.connect(partial(self.buildMirrorMapCallback, self.treeWidgetSourceTargets))
        self.doubleSpinBoxPositionTolerance.valueChanged.connect(partial(self.doubleSpinValueChangeCallback, self.doubleSpinBoxPositionTolerance))
        self.comboBoxMirrorMapAxe.currentIndexChanged.connect(partial(self.comboBoxIndexChangedCallback, self.comboBoxMirrorMapAxe))

        # Options for the sliders
        #
        self.checkBoxAutoExpand.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxAutoExpand))
        self.pushButtonCleanSliders.clicked.connect(self.cleanSlidersCallback)
        self.pushButtonSelectNonZeroSliders.clicked.connect(partial(self.selectNonZeroSlidersCallback, self.treeWidgetSourceTargets))
        self.pushButtonResetSliders.clicked.connect(self.resetSlidersCallback)
        self.pushButtonSetValue.clicked.connect(self.setSlidersCallback)
        self.radioButtonAbsolute.clicked.connect(lambda: self.pushButtonSetValue.setText('Set Value'))
        self.radioButtonRelatif.clicked.connect(lambda: self.pushButtonSetValue.setText('Add Value'))

        # callbacks for the shape tools
        #
        self.checkBoxTopology.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxTopology))
        self.checkBoxAddToBlendShape.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxAddToBlendShape))

        self.pushButtonCreateBlendShape.clicked.connect(partial(self.createBlendShapeCallBack, self.lineEditBlendShapeSource, self.treeWidgetSourceTargets, self.pushButtonRefreshSourceBlendShape))
        self.comboBoxDeformationOrder.currentIndexChanged.connect(partial(self.comboBoxIndexChangedCallback, self.comboBoxDeformationOrder))

        self.pushButtonDeleteBlendShape.clicked.connect(partial(self.deleteBlendShapeCallback, self.lineEditBlendShapeSource, self.treeWidgetSourceTargets, self.pushButtonRefreshSourceBlendShape))
        self.checkBoxDeleteShapes.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxDeleteShapes))

        self.pushButtonAddGeometry.clicked.connect(partial(self.addGeometryToBlendShapeCallback, self.lineEditBlendShapeSource, self.treeWidgetSourceTargets))
        self.pushButtonRemoveGeometry.clicked.connect(partial(self.removeGeometryFromBlendShapeCallback, self.lineEditBlendShapeSource, self.treeWidgetSourceTargets))

        self.pushButtonPruneBlendShape.clicked.connect(partial(self.pruneBlendShapeCallback, self.treeWidgetSourceTargets))
        self.pushButtonBakeTopology.clicked.connect(partial(self.bakeTopologyCallback, self.treeWidgetSourceTargets))
        self.pushButtonRegenerateShapes.clicked.connect(partial(self.regenerateShapesCallback, self.treeWidgetSourceTargets, self.progressBarBlendShapeOperations))

        self.checkBoxForceGeneration.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxForceGeneration))
        self.checkBoxForceConnection.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxForceConnection))
        self.checkBoxForceUnlock.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxForceUnlock))

        self.pushButtonAddShape.clicked.connect(partial(self.addShapeCallback, self.treeWidgetSourceTargets))
        self.checkBoxAddInBetween.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxAddInBetween))
        self.doubleSpinBoxInbetweenWeight.valueChanged.connect(partial(self.doubleSpinValueChangeCallback, self.doubleSpinBoxInbetweenWeight))

        self.pushButtonMoveShape.clicked.connect(partial(self.moveShapeCallback, self.treeWidgetSourceTargets))

        self.pushButtonRemoveShape.clicked.connect(partial(self.removeShapeCallback, self.treeWidgetSourceTargets))
        self.checkBoxRemoveInbetweenAsWell.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxRemoveInbetweenAsWell))

        self.pushButtonDeleteShape.clicked.connect(partial(self.deleteShapeCallback, self.treeWidgetSourceTargets, self.progressBarBlendShapeOperations))
        self.pushButtonRegenerateShape.clicked.connect(partial(self.regenerateShapeCallback, self.treeWidgetSourceTargets, self.progressBarBlendShapeOperations))

        self.pushButtonSwapShape.clicked.connect(partial(self.swapTargetCallback, self.treeWidgetSourceTargets))

        self.pushButtonMirrorShape.clicked.connect(partial(self.mirrorShapeCallback, self.treeWidgetSourceTargets, False))
        self.pushButtonFlipShape.clicked.connect(partial(self.mirrorShapeCallback, self.treeWidgetSourceTargets, True))
        self.checkBoxMirrorFlipAsNewShape.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxMirrorFlipAsNewShape))

        self.pushButtonDuplicateShape.clicked.connect(partial(self.duplicateShapeCallback, self.treeWidgetSourceTargets))
        self.checkBoxDuplicateBaseShape.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxDuplicateBaseShape))

        self.pushButtonExtractShapeXYZ.clicked.connect(partial(self.extractShapeXYZCallback, self.treeWidgetSourceTargets))

        self.pushButtonSelectMoved.clicked.connect(partial(self.selectMovedCallback, self.treeWidgetSourceTargets))
        self.doubleSpinBoxMovedTolerance.valueChanged.connect(partial(self.doubleSpinValueChangeCallback, self.doubleSpinBoxMovedTolerance))

        self.pushButtonCopyVerticesSelection.clicked.connect(self.copySelectionCallback)
        self.pushButtonPasteVerticesSelection.clicked.connect(self.pasteSelectionCallback)

        # callbacks for the weight tools
        #
        self.doubleSpinBoxSelectionThreshold.valueChanged.connect(partial(self.doubleSpinValueChangeCallback, self.doubleSpinBoxSelectionThreshold))
        self.checkBoxSelectionInverse.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxSelectionInverse))

        self.checkBoxReRange.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxReRange))

        self.doubleSpinBoxNorm.valueChanged.connect(partial(self.doubleSpinValueChangeCallback, self.doubleSpinBoxNorm))
        self.checkBoxNormBelow.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxNormBelow))
        self.checkBoxNormAbove.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxNormAbove))

        self.doubleSpinBoxPruneThreshold.valueChanged.connect(partial(self.doubleSpinValueChangeCallback, self.doubleSpinBoxPruneThreshold))

        self.pushButtonPaintBlendShapeWeightsTool.toggled.connect(partial(self.paintBlendShapeWeightsToolCheckedCallback, self.treeWidgetSourceTargets))

        self.pushButtonSelectTargetWeightedVertices.clicked.connect(partial(self.selectTargetWeightedVerticesCallback, self.treeWidgetSourceTargets))
        self.pushButtonCopyTargetWeights.clicked.connect(partial(self.copyTargetWeightsCallback, self.treeWidgetSourceTargets, self.treeWidgetDestinationTargets))
        self.pushButtonReverseTargetWeights.clicked.connect(partial(self.reverseTargetWeightsCallback, self.treeWidgetSourceTargets))
        self.pushButtonMirrorTargetWeights.clicked.connect(partial(self.mirrorTargetWeighsCallback, self.treeWidgetSourceTargets, False))
        self.pushButtonFlipTargetWeights.clicked.connect(partial(self.mirrorTargetWeighsCallback, self.treeWidgetSourceTargets, True))

        self.pushButtonNormalizeTargetWeights.clicked.connect(partial(self.normalizeTargetsWeightsCallback, self.treeWidgetSourceTargets, self.treeWidgetDestinationTargets, self.progressBarBlendShapeOperations))
        self.pushButtonPruneTargetWeights.clicked.connect(partial(self.pruneTargetsWeightsCallback, self.treeWidgetSourceTargets, self.progressBarBlendShapeOperations))

        self.pushButtonSetTargetWeights.clicked.connect(partial(self.setTargetWeightCallback, self.treeWidgetSourceTargets, self.progressBarBlendShapeOperations))
        self.doubleSpinBoxWeightValue.valueChanged.connect(partial(self.doubleSpinValueChangeCallback, self.doubleSpinBoxWeightValue))

        self.pushButtonCopyDeformerWeightsSelection.clicked.connect(partial(self.copyComponentWeightCallback, self.treeWidgetSourceTargets, self.progressBarBlendShapeOperations))
        self.pushButtonPasteDeformerWeightsSelection.clicked.connect(partial(self.pasteComponentWeightCallback, self.treeWidgetDestinationTargets, self.progressBarBlendShapeOperations))

        # callbacks for the rig facial rig
        #
        self.pushButtonImportFacialTemplate.clicked.connect(partial(self.loadSceneCallback, namespace='', lineEdit=self.lineEditFacialTemplate, mode='import', newScene=False))
        self.lineEditNamespaceShapes.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditNamespaceShapes))
        self.pushButtonReferenceShapesScene.clicked.connect(partial(self.loadSceneCallback, namespace='SHP', lineEdit=self.lineEditShapeScene, mode='reference', newScene=False))
        self.pushButtonImportFacialGroups.clicked.connect(partial(self.loadSceneCallback, namespace='', lineEdit=self.lineEditFacialGroups, mode='import', newScene=False))
        self.lineEditNamespaceFacePanel.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditNamespaceFacePanel))
        self.pushButtonReferenceFacePanel.clicked.connect(partial(self.loadSceneCallback, namespace='FACE', lineEdit=self.lineEditFacePanel, mode='reference', newScene=False))

        self.pushButtonChooseFacialDescriptionFile.clicked.connect(partial(self.chooseFileCallback, self.lineEditFacialDescriptionFile, '*.json', 'Choose description file'))
        self.lineEditFacialDescriptionFile.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditFacialDescriptionFile))

        self.lineEditLinkerName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditLinkerName))

        self.pushButtonAddBlendShape.clicked.connect(partial(self.addNodeToListWidgetCallback, self.listWidgetBlendShapes, types=['dagNode', 'blendShape'], allowDuplicates=False))
        self.pushButtonRemoveBlendShape.clicked.connect(partial(self.removeObjectFromListWidgetCallback, self.listWidgetBlendShapes))
        self.pushButtonCreateBlendShapeLinker.clicked.connect(self.createBlendShapeLinkerCallback)

        self.pushButtonSelectChannelsNode.clicked.connect(partial(self.selectObjectCallback, self.lineEditChannelsNode))
        self.lineEditChannelsNode.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditChannelsNode))

        self.pushButtonConnectFaceControls.clicked.connect(partial(self.connectFaceCallback, self.lineEditChannelsNode, self.lineEditFacialDescriptionFile, self.lineEditNamespaceFacePanel))
        self.pushButtonDisconnectFaceControls.clicked.connect(partial(self.disconnectFaceCallback, self.lineEditChannelsNode))

        self.pushButtonSelectLookNode.clicked.connect(partial(self.selectObjectCallback, self.lineEditLookNode))
        self.lineEditLookNode.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditLookNode))
        self.lineEditEyeControlBaseName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditEyeControlBaseName))
        self.checkBoxCrazyAttr.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxCrazyAttr))
        self.checkBoxCrossAttr.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxCrossAttr))
        self.pushButtonConnectLookAt.clicked.connect(self.connectLookAtCallback)

        self.pushButtonSelectPoseNode.clicked.connect(partial(self.selectObjectCallback, self.lineEditPoseNode))
        self.lineEditPoseNode.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditPoseNode))
        self.lineEditEyeToonBaseName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditEyeToonBaseName))
        self.lineEditEyeToonLocations.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditEyeToonLocations))
        self.pushButtonConnectIris.clicked.connect(self.connectIrisPupilleCallback)

        self.lineEditEyeLidBaseName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditEyeLidBaseName))
        self.pushButtonCompensateEyeLidScale.clicked.connect(self.compensateEyelidsScaleCallback)

        self.lineEditEyeBallGroupBaseName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditEyeBallGroupBaseName))
        self.lineEditEyeBallMeshBaseName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditEyeBallMeshBaseName))
        self.lineEditSpecularMeshBaseName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditSpecularMeshBaseName))
        self.lineEditSpecularControlBaseName.textChanged.connect(partial(self.lineEditTextChangedCallback, self.lineEditSpecularControlBaseName))
        self.pushButtonConnectSpecular.clicked.connect(self.connectSpecularCallback)

        # callbacks for the nsTpl
        #
        # Create the frame callback
        #
        self.toolButtonControlGroups.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonControlGroups, self.frameControlGroups))
        self.collapseState(self.toolButtonControlGroups, self.frameControlGroups)

        self.toolButtonPoses.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonPoses, self.framePoses))
        self.collapseState(self.toolButtonPoses, self.framePoses)
        # UI updates
        #
        self.pushButtonCreateCg.setIcon(res.icon('createCg'))
        self.pushButtonDeleteCg.setIcon(res.icon('deleteCg'))
        self.pushButtonParentCg.setIcon(res.icon('parentCg'))
        self.pushButtonUnparentCg.setIcon(res.icon('unparentCg'))
        self.pushButtonAddTemplate.setIcon(res.icon('addTemplate'))
        self.pushButtonBuildCg.setIcon(res.icon('buildCg'))

        # More inits
        #
        self.progressBarControlGroups.setVisible(False)
        self.progressBarTemplates.setVisible(False)
        self.progressBarControls.setVisible(False)

        regExp = QRegExp('^[a-z]{1}([a-z]|[A-Z])*')
        validator = QRegExpValidator(regExp)
        self.lineEditName.setValidator(validator)
        validator = QIntValidator()
        validator.setBottom(0)
        self.lineEditIndex.setValidator(validator)

        # pass widgets to treeWidgetControlGroups object
        #
        self.treeWidgetControlGroups.progressBar = self.progressBarControlGroups
        self.treeWidgetControlGroups.treeWidgetTemplates = self.treeWidgetTemplates
        self.treeWidgetControlGroups.treeWidgetControls = self.treeWidgetControls
        self.treeWidgetControlGroups.lineEditFilterCgByName = self.lineEditFilterCgByName

        self.treeWidgetTemplates.progressBar = self.progressBarTemplates
        self.treeWidgetTemplates.comboBoxLocation = self.comboBoxLocation
        self.treeWidgetTemplates.checkBoxIsMirrored = self.checkBoxIsMirrored
        self.treeWidgetTemplates.lineEditFilterTemplateByName = self.lineEditFilterTemplateByName
        self.treeWidgetTemplates.interactiveSelectFunction = partial(self.selectItems, self.treeWidgetTemplates)

        self.treeWidgetControls.progressBar = self.progressBarControls
        self.treeWidgetControls.lineEditFilterControlByName = self.lineEditFilterControlByName
        self.treeWidgetControls.interactiveSelectFunction = partial(self.selectItems, self.treeWidgetControls)

        self.toolButtonRemoveTemplate.setMenu(self.treeWidgetTemplates.removeTemplateMenu)
        self.toolButtonRemoveTemplate.setPopupMode(QToolButton.MenuButtonPopup)

        self.toolButtonParentTemplate.setMenu(self.treeWidgetTemplates.parentTemplateMenu)
        self.toolButtonParentTemplate.setPopupMode(QToolButton.MenuButtonPopup)

        self.toolButtonUnparentTemplate.setMenu(self.treeWidgetTemplates.unparentTemplateMenu)
        self.toolButtonUnparentTemplate.setPopupMode(QToolButton.MenuButtonPopup)

        self.treeWidgetTemplates.treeWidgetControlGroups = self.treeWidgetControlGroups
        self.treeWidgetTemplates.templateSettings = self.groupBoxSettings

        self.treeWidgetControls.treeWidgetControlGroups = self.treeWidgetControlGroups

        self.toolButtonRemoveMember.setMenu(self.treeWidgetControls.removeMemberMenu)
        self.toolButtonRemoveMember.setPopupMode(QToolButton.MenuButtonPopup)

        self.toolButtonParentMember.setMenu(self.treeWidgetControls.parentMemberMenu)
        self.toolButtonParentMember.setPopupMode(QToolButton.MenuButtonPopup)

        self.toolButtonUnparentMember.setMenu(self.treeWidgetControls.unparentMemberMenu)
        self.toolButtonUnparentMember.setPopupMode(QToolButton.MenuButtonPopup)

        # signal connections
        #
        self.lineEditFilterCgByName.textChanged.connect(self.treeWidgetControlGroups.filterCgCallback)
        self.splitterCg.splitterMoved.connect(partial(self.splitterMovedCallBack, self.splitterCg))
        self.pushButtonCreateCg.clicked.connect(self.treeWidgetControlGroups.createCgCallback)
        self.pushButtonDeleteCg.clicked.connect(self.treeWidgetControlGroups.deleteCgCallback)
        self.pushButtonParentCg.clicked.connect(self.treeWidgetControlGroups.parentCgCallback)
        self.pushButtonUnparentCg.clicked.connect(self.treeWidgetControlGroups.unparentCgCallback)
        self.pushButtonAddTemplate.clicked.connect(self.treeWidgetControlGroups.addTemplateCallback)
        self.pushButtonBuildCg.clicked.connect(self.treeWidgetControlGroups.buildCgCallback)

        self.lineEditFilterTemplateByName.textChanged.connect(self.treeWidgetTemplates.filterTemplatesCallback)
        self.comboBoxRotateOrder.currentIndexChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.comboBoxRotateOrder))
        self.checkBoxIsBuilt.stateChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.checkBoxIsBuilt))
        self.comboBoxBuiltType.currentIndexChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.comboBoxBuiltType))

        self.comboBoxLocation.currentIndexChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.comboBoxLocation))
        self.comboBoxLocation.currentIndexChanged.connect(self.treeWidgetTemplates.locationChangedCallback)

        self.comboBoxParentScale.currentIndexChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.comboBoxParentScale))
        self.checkBoxIsMirrored.stateChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.checkBoxIsMirrored))
        self.comboBoxMirrorType.currentIndexChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.comboBoxMirrorType))
        self.lineEditName.textChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.lineEditName))
        self.lineEditIndex.textChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.lineEditIndex))
        self.comboBoxRootPrefix.currentIndexChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.comboBoxRootPrefix))
        self.comboBoxControlPrefix.currentIndexChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.comboBoxControlPrefix))
        self.comboBoxSkPrefix.currentIndexChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.comboBoxSkPrefix))
        self.checkBoxCtrlSet.stateChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.checkBoxCtrlSet))
        self.checkBoxSkinSet.stateChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.checkBoxSkinSet))
        self.comboBoxIconType.currentIndexChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.comboBoxIconType))
        self.checkBoxbuildPoseNode.stateChanged.connect(partial(self.treeWidgetTemplates.setSettingCallback, self.checkBoxbuildPoseNode))

        self.pushButtonSelectTemplate.clicked.connect(self.treeWidgetTemplates.selectTemplateCallback)
        self.toolButtonRemoveTemplate.clicked.connect(self.treeWidgetTemplates.removeTemplateCallback)
        self.toolButtonParentTemplate.clicked.connect(self.treeWidgetTemplates.parentTemplateCallback)
        self.toolButtonUnparentTemplate.clicked.connect(self.treeWidgetTemplates.unparentTemplateCallback)

        self.lineEditFilterControlByName.textChanged.connect(self.treeWidgetControls.filterControlsCallback)
        self.pushButtonSelectMember.clicked.connect(self.treeWidgetControls.selectControlCallback)
        self.toolButtonRemoveMember.clicked.connect(self.treeWidgetControls.removeMembersCallback)
        self.toolButtonParentMember.clicked.connect(self.treeWidgetControls.parentControlCallback)
        self.toolButtonUnparentMember.clicked.connect(self.treeWidgetControls.unparentControlCallback)

        self.pushButtonAddPoseNode.clicked.connect(self.treeWidgetControls.addPoseNodeCallBack)
        self.pushButtonRemovePoseNode.clicked.connect(self.treeWidgetControls.removePoseNodeCallBack)
        # Create the tab callback
        #
        self.tabWidgetMembers.currentChanged.connect(self.tabWidgetMembersCurrentChangedCallback)
        # Inits for poses part
        #
        self.pushButtonRefreshPoses.setIcon(res.icon('refreshEnable'))
        self.pushButtonRefreshPoses.setIconSize(size)

        self.progressBarPoses.setVisible(False)
        self.listWidgetPose.progressBarPoses = self.progressBarPoses
        self.listWidgetPose.lineEditPoseFolder = self.lineEditPoseFolder
        self.listWidgetPose.ittWidget = self.inTangentTypeComboBox
        self.listWidgetPose.ottWidget = self.outTangentTypeComboBox
        self.listWidgetPose.preInfinityWidget = self.preInfinityComboBox
        self.listWidgetPose.postInfinityWidget = self.postInfinityComboBox
        self.listWidgetPose.staticCurves = self.checkBoxStaticCurves
        # callback for the poses part
        #
        # Fill the UI with the default values or stored optionVar
        #
        self.pushButtonPickDriverChannel.clicked.connect(partial(self.listWidgetPose.pickDriverCallback, self.lineEditDriverChannel))
        self.pushButtonSelectDriver.clicked.connect(partial(self.listWidgetPose.selectDriverCallback, self.lineEditDriverChannel))
        self.pushButtonResetDriver.clicked.connect(partial(self.listWidgetPose.resetDriverCallback, self.lineEditDriverChannel))

        self.lineEditDriverChannel.textEdited.connect(partial(self.listWidgetPose.pickDriverCallback, self.lineEditDriverChannel))

        self.pushButtonPickControlGroup.clicked.connect(partial(self.listWidgetPose.pickCgCallback, self.lineEditControlGroup))
        self.pushButtonSelectCg.clicked.connect(partial(self.listWidgetPose.selectControlGroupCallback, self.lineEditControlGroup))
        self.pushButtonGoToBindPoseCg.clicked.connect(partial(self.listWidgetPose.goToBindPoseControlGroupCallBack, self.lineEditControlGroup))

        self.lineEditControlGroup.textEdited.connect(partial(self.listWidgetPose.pickCgCallback, self.lineEditControlGroup))

        self.pushButtonCreatePose.clicked.connect(self.listWidgetPose.createPoseCgCallback)
        self.pushButtonRestorePose.clicked.connect(self.listWidgetPose.restorePoseCgCallback)
        self.pushButtonStorePose.clicked.connect(self.listWidgetPose.storePoseCgCallback)
        self.pushButtonDeletePose.clicked.connect(self.listWidgetPose.removePoseCgCallback)

        self.pushButtonMirrorToRight.clicked.connect(partial(self.listWidgetPose.mirrorPoseCgCallback, 'right', False))
        self.pushButtonFlipPose.clicked.connect(partial(self.listWidgetPose.mirrorPoseCgCallback, 'right', True))
        self.pushButtonMirrorToLeft.clicked.connect(partial(self.listWidgetPose.mirrorPoseCgCallback, 'left', False))

        self.pushButtonPreviousPose.clicked.connect(partial(self.listWidgetPose.goToPose, direction='previous'))
        self.pushButtonNextPose.clicked.connect(partial(self.listWidgetPose.goToPose, direction='next'))

        self.isOptionVarExistsForWidget(self.lineEditPoseFolder)
        self.listWidgetPose.refreshPosesListCallback(self.lineEditPoseFolder)  # refresh the list of poses
        self.pushButtonChoosePoseFolder.clicked.connect(partial(self.chooseFileCallback, self.lineEditPoseFolder, '*.pose', 'Choose Poses Folder', 3))
        self.lineEditPoseFolder.textChanged.connect(partial(self.listWidgetPose.refreshPosesListCallback, self.lineEditPoseFolder))
        self.pushButtonRefreshPoses.clicked.connect(partial(self.listWidgetPose.refreshPosesListCallback, self.lineEditPoseFolder))

        self.pushButtonSavePose.clicked.connect(self.listWidgetPose.saveControlGroupPoseCallback)
        self.pushButtonLoadPose.clicked.connect(self.listWidgetPose.loadControlGroupPoseCallback)

        self.splitterPoses.splitterMoved.connect(partial(self.splitterMovedCallBack, self.splitterPoses))

        # Restore the position of the different splitters
        #
        self.restoreSplitterPos(self.splitterCg)
        self.restoreSplitterPos(self.splitterPoses)

        # Creation of a scriptJob to fill the cgGroup, control and nsTpl treeWidget when a scene is flushed
        #

        self.flushedCgCallbackId = cmds.scriptJob(conditionTrue=['flushingScene', self.treeWidgetControlGroups.refreshControlGroupsCallback])
        self.flushedTplCallbackId = cmds.scriptJob(conditionTrue=['flushingScene', self.treeWidgetTemplates.refreshTemplatesCallback])
        self.flushedCtrlCallbackId = cmds.scriptJob(conditionTrue=['flushingScene', self.treeWidgetControls.refreshControlsCallback])

    def showEvent(self, *args, **kwargs):
        if self.isCollapse(self.frameBlendShapes):
            self.splitterBlendShapes.moveSplitter(self.toolButtonBlendShapes.height(), 1)

        if self.isCollapse(self.frameSliders):
            self.splitterBlendShapeTools.moveSplitter(self.toolButtonSliders.height(), 1)
        return QMainWindow.showEvent(self, *args, **kwargs)

    def __del__(self):
        '''
        Destructor
        '''
        if self.flushedCgCallbackId:
            print 'Cleaning Cg scriptJob...'
            cmds.scriptJob(kill=self.flushedCgCallbackId)

        if self.flushedTplCallbackId:
            print 'Cleaning Tpl scriptJob...'
            cmds.scriptJob(kill=self.flushedTplCallbackId)

        if self.flushedCtrlCallbackId:
            print 'Cleaning Ctrl scriptJob...'
            cmds.scriptJob(kill=self.flushedCtrlCallbackId)

        # Patch to clean eventual jobs from plug-ins
        #
        callbacks = cmds.scriptJob(lj=True)
        for callback in callbacks:
            if 'syncSelectionCallback' in callback:
                cbId = int(callback.split(':')[0])
                try:
                    cmds.scriptJob(k=cbId, f=True)
                    print 'Cleaning syncSelectionCallback scriptJob id {0}...'.format(cbId)
                except:
                    continue

        print 'Closing facial ToolBox...'

    def closeEvent(self, *args):
        '''
        Capture the close event of the QMainWindow
        '''
        cmds.setToolTo('selectSuperContext')
        self.__del__()

    def refreshBlendShapeSplitters(self, toolButton, frame, splitter, index):
        """
        Called each time a frame is collapse
        :param toolButton: The toolButton in the widget at index index
        :param frame: The collapsable frame in the widget at index index
        :param splitter: The splitter
        :param index: The index of the widget in the splitter
        """
        if isinstance(toolButton, QToolButton) and isinstance(frame, QFrame) and isinstance(splitter, QSplitter):
            if self.isCollapse(frame):
                if index <= splitter.count():
                    # print('[refreshBlendShapeSplitters] {0}, {1}, {2}, {3}'.format(toolButton.objectName(), frame.objectName(), splitter.objectName(), index))
                    splitter.moveSplitter(25, index)

    def blendShapeSplitterMovedCallback(self, toolButton, frame, pos, index):
        """
        Called each time a splitter handle is moved
        :param toolButton: The toolButton in the widget at index index
        :param frame: The collapsable frame in the widget at index index
        :param splitter: The splitter
        :param pos: the new position
        :param index: The index of the widget in the splitter
        """
        if isinstance(toolButton, QToolButton) and isinstance(frame, QFrame):
            if self.isCollapse(frame):
                widgetParent = frame.parent()  # a collapsable frame in a splitter is stored in a widget
                splitter = widgetParent.parent()
                if isinstance(splitter, QSplitter):
                    splitter.indexOf(widgetParent)
                    # print('[blendShapeSplitterMovedCallback] {0}, {1}, {2}, {3}, {4}'.format(toolButton.objectName(), frame.objectName(), splitter.objectName(), pos, index))
                    splitter.blockSignals(True)
                    splitter.moveSplitter(toolButton.height(), index)
                    splitter.blockSignals(False)

    @undoable
    def selectItems(self, treeWidget=None):
        """Select the Maya nodes represented by the selected items
        :param QTreeWidget treeWidget: The tree widget
        """
        if isinstance(treeWidget, QTreeWidget):
            selectedItems = treeWidget.selectedItems()
            if selectedItems:

                # currentMayaSelection = cmds.ls(sl=True) or []
                # print 'currentMayaSelection:', currentMayaSelection
                # cmds.select(cl=True)
                currentToolSelection = []
                for item in selectedItems:
                    itemName = item.text(0)
                    if not cmds.objExists(itemName):
                        continue

                    currentToolSelection.append(itemName)

                if currentToolSelection:
                    cmds.select(currentToolSelection)

                # print 'currentToolSelection:', currentToolSelection

###############################################################################
#                 for node in currentMayaSelection:
#                     if cmds.attributeQuery('nodeType', n=node, exists=True):
#                         if node not in currentToolSelection:
#                             currentMayaSelection.pop(currentMayaSelection.index(node))
#
#                 selection = currentMayaSelection + currentToolSelection
#                 if selection:
#                     cmds.select(selection)
###############################################################################

    def menuContextTreeWidgetSourceTargets(self, point):
        '''
        '''
        sourceTreeWidgetItem = self.treeWidgetSourceTargets.currentItem()
        sourceTreeWidgetItemsList = self.treeWidgetSourceTargets.selectedItems()
        sourceSelectionLength = len(sourceTreeWidgetItemsList)

        destTreeWidgetItemsList = self.treeWidgetDestinationTargets.selectedItems()
        destSelectionLength = len(destTreeWidgetItemsList)

        if isinstance(sourceTreeWidgetItem, QTreeWidgetItem):
            treeWidget = sourceTreeWidgetItem.treeWidget()
            currentColumn = self.treeWidgetSourceTargets.currentColumn()
            # print currentColumn
            blendShapeNode = self.getTreeWidgetTopLevelItem(sourceTreeWidgetItem)
            if cmds.objExists(blendShapeNode):
                menu = QMenu(self)
                action = menu.addAction("Refresh")
                action.triggered.connect(partial(self.refreshBlendShapeTreeListCallback, blendShapeNode, treeWidget))

                action = menu.addAction("Rename")
                action.triggered.connect(partial(self.renameItem, sourceTreeWidgetItem))
                if sourceSelectionLength > 1:
                    action.setEnabled(False)

                action = menu.addAction("Select")
                action.triggered.connect(partial(self.selectItemsCallback, self.treeWidgetSourceTargets))

                menu.addSeparator()

                if currentColumn == 0:  # blendShape selected

                        action = menu.addAction("Load as destination")
                        action.triggered.connect(partial(self.loadBlendShape, self.treeWidgetSourceTargets, self.treeWidgetDestinationTargets))

                        action = menu.addAction("Add geometry(ies)")
                        action.triggered.connect(partial(self.addGeometryToBlendShapeCallback, self.lineEditBlendShapeSource, self.treeWidgetSourceTargets))

                        action = menu.addAction("Regenerate targets")
                        action.triggered.connect(partial(self.regenerateShapesCallback, self.treeWidgetSourceTargets, progressBar=self.progressBarBlendShapeOperations))

                        action = menu.addAction("Prune blendShape")
                        action.triggered.connect(partial(self.pruneBlendShapeCallback, self.treeWidgetSourceTargets))

                        menu.addSeparator()
                        action = menu.addAction("Connect source > destination")
                        action.triggered.connect(self.connectToDestinationBlendShapeCallback)
                        action.setEnabled(False)
                        if sourceSelectionLength == 1 and destSelectionLength == 1 and self.isTreeWidgetSelectionType(self.treeWidgetDestinationTargets, selectionType='blendShape'):
                            action.setEnabled(True)

                elif currentColumn == 1:  # deformed object selected

                        action = menu.addAction("Remove geometry(ies)")
                        action.triggered.connect(partial(self.removeGeometryFromBlendShapeCallback, self.lineEditBlendShapeSource, self.treeWidgetSourceTargets))

                        action = menu.addAction("Add target(s)")
                        action.triggered.connect(partial(self.addShapeCallback, self.treeWidgetSourceTargets))

                elif currentColumn == 2:  # alias selected

                        action = menu.addAction("Connect to destination target")
                        action.triggered.connect(partial(self.connectToDestinationTargetCallback, self.treeWidgetSourceTargets, self.treeWidgetDestinationTargets))
                        action.setEnabled(False)
                        if sourceSelectionLength == 1 and self.isTreeWidgetSelectionType(self.treeWidgetDestinationTargets, selectionType='alias'):
                            action.setEnabled(True)

                        disconnectSubMenu = menu.addMenu('Disconnection')
                        disconnectSourceAction = disconnectSubMenu.addAction("Disconnect source")
                        disconnectSourceAction.triggered.connect(partial(self.disconnectTargetCallback, self.treeWidgetSourceTargets, self.treeWidgetDestinationTargets, source=True, destination=False))
                        disconnectDestAction = disconnectSubMenu.addAction("Disconnect destination")
                        disconnectDestAction.triggered.connect(partial(self.disconnectTargetCallback, self.treeWidgetSourceTargets, self.treeWidgetDestinationTargets, source=False, destination=True))
                        disconnectBothAction = disconnectSubMenu.addAction("Disconnect both")
                        disconnectBothAction.triggered.connect(partial(self.disconnectTargetCallback, self.treeWidgetSourceTargets, self.treeWidgetDestinationTargets, source=True, destination=True))

                elif currentColumn == 3:  # target selected

                        action = menu.addAction("Remove target(s)")
                        action.triggered.connect(partial(self.removeShapeCallback, self.treeWidgetSourceTargets))

                        action = menu.addAction("Add inbetween")
                        action.triggered.connect(partial(self.addShapeCallback, self.treeWidgetSourceTargets))
                        if sourceSelectionLength > 1:
                            action.setEnabled(False)

                        action = menu.addAction("Regenerate target(s)")
                        action.triggered.connect(partial(self.regenerateShapeCallback, self.treeWidgetSourceTargets, progressBar=self.progressBarBlendShapeOperations))
                        if not self.isTreeWidgetSelectionType(self.treeWidgetSourceTargets, 'alias'):  # Be sure that all the selected items are aliases
                            action.setEnabled(False)

                elif currentColumn == 4:  # inbetween selected

                        action = menu.addAction("Remove inbetween(s)")
                        action.triggered.connect(partial(self.removeShapeCallback, self.treeWidgetSourceTargets))

                        action = menu.addAction("Regenerate inbetween(s)")
                        action.triggered.connect(partial(self.regenerateShapeCallback, self.treeWidgetSourceTargets, progressBar=self.progressBarBlendShapeOperations))
                        if not self.isTreeWidgetSelectionType(self.treeWidgetSourceTargets, 'inbetween'):  # Be sure that all the selected items are inbetweens
                            action.setEnabled(False)

                menu.exec_(QCursor.pos())

    def menuContextTreeWidgetDestinationTargets(self, point):
        '''
        '''
        sourceSelectionLength = len(self.treeWidgetSourceTargets.selectedItems())

        destTreeWidgetItem = self.treeWidgetDestinationTargets.currentItem()
        destTreeWidgetItemsList = self.treeWidgetDestinationTargets.selectedItems()
        destSelectionLength = len(destTreeWidgetItemsList)

        if isinstance(destTreeWidgetItem, QTreeWidgetItem):
            treeWidget = destTreeWidgetItem.treeWidget()
            currentColumn = self.treeWidgetDestinationTargets.currentColumn()
            # print currentColumn
            blendShapeNode = self.getTreeWidgetTopLevelItem(destTreeWidgetItem)
            if cmds.objExists(blendShapeNode):
                menu = QMenu(self)
                action = menu.addAction("Refresh")
                action.triggered.connect(partial(self.refreshBlendShapeTreeListCallback, blendShapeNode, treeWidget))

                action = menu.addAction("Rename")
                action.triggered.connect(partial(self.renameItem, destTreeWidgetItem))
                if destSelectionLength > 1:
                    action.setEnabled(False)

                action = menu.addAction("Select")
                action.triggered.connect(partial(self.selectItemsCallback, self.treeWidgetDestinationTargets))

                menu.addSeparator()

                if currentColumn == 0:  # blendShape selected

                        action = menu.addAction("Load as source")
                        action.triggered.connect(partial(self.loadBlendShape, self.treeWidgetDestinationTargets, self.treeWidgetSourceTargets))

                        menu.addSeparator()
                        action = menu.addAction("Disconnect source > destination")
                        action.setEnabled(False)
                        if self.isTreeWidgetSelectionType(self.treeWidgetDestinationTargets, selectionType='blendShape'):
                            action.setEnabled(True)
                        action.triggered.connect(self.disconnectBlendShapeCallback)

                elif currentColumn == 2:  # alias selected

                    action = menu.addAction("Connect to source target")
                    action.triggered.connect(partial(self.connectToDestinationTargetCallback, self.treeWidgetSourceTargets, self.treeWidgetDestinationTargets))
                    action.setEnabled(False)
                    if sourceSelectionLength == 1 and self.isTreeWidgetSelectionType(self.treeWidgetSourceTargets, selectionType='alias'):
                        action.setEnabled(True)

                    disconnectSubMenu = menu.addMenu('Disconnection')
                    disconnectSourceAction = disconnectSubMenu.addAction("Disconnect source")
                    disconnectSourceAction.triggered.connect(partial(self.disconnectTargetCallback, self.treeWidgetDestinationTargets, self.treeWidgetSourceTargets, source=True, destination=False))
                    disconnectDestAction = disconnectSubMenu.addAction("Disconnect destination")
                    disconnectDestAction.triggered.connect(partial(self.disconnectTargetCallback, self.treeWidgetDestinationTargets, self.treeWidgetSourceTargets, source=False, destination=True))
                    disconnectBothAction = disconnectSubMenu.addAction("Disconnect both")
                    disconnectBothAction.triggered.connect(partial(self.disconnectTargetCallback, self.treeWidgetDestinationTargets, self.treeWidgetSourceTargets, source=True, destination=True))

                menu.exec_(QCursor.pos())

    @undoable
    def connectToDestinationBlendShapeCallback(self):
        """
        Connect all the common alias from treeWidget source targets to treeWidget destination targets
        """
        sourceSelectedItems = self.treeWidgetSourceTargets.selectedItems()
        destSelectedItems = self.treeWidgetDestinationTargets.selectedItems()
        if sourceSelectedItems and destSelectedItems:
            sourceSelectedItem = sourceSelectedItems[0]
            destSelectedItem = destSelectedItems[0]
            if (self.isTreeWidgetSelectionType(self.treeWidgetSourceTargets, selectionType='blendShape') and
               self.isTreeWidgetSelectionType(self.treeWidgetDestinationTargets, selectionType='blendShape')):
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(sourceSelectedItem)
                sourceBlendShapeNode = infos[0]

                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(destSelectedItem)
                destBlendShapeNode = infos[0]

                blendShapeLib.connectBlendShapes(sourceBlendShapeNode, destBlendShapeNode, force=True)

                self.refreshBlendShapeTreeListCallback(sourceBlendShapeNode, self.treeWidgetSourceTargets)
                self.refreshBlendShapeTreeListCallback(destBlendShapeNode, self.treeWidgetDestinationTargets)

    @undoable
    def disconnectBlendShapeCallback(self):
        """
        Disconnect all the targets of the destination blendShape
        """
        destSelectedItems = self.treeWidgetDestinationTargets.selectedItems()
        if destSelectedItems:
            destSelectedItem = destSelectedItems[0]
            if self.isTreeWidgetSelectionType(self.treeWidgetDestinationTargets, selectionType='blendShape'):
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(destSelectedItem)
                destBlendShapeNode = infos[0]

                blendShapeLib.disconnectBlendShapes(destBlendShapeNode, force=True)

                self.refreshBlendShapeTreeListCallback(destBlendShapeNode, self.treeWidgetDestinationTargets)
                if self.treeWidgetSourceTargets.topLevelItemCount():
                    topLevelItem = self.treeWidgetSourceTargets.topLevelItem(0)
                    otherBlendShapeNode = topLevelItem.text(0)
                    self.refreshBlendShapeTreeListCallback(otherBlendShapeNode, self.treeWidgetSourceTargets)

    @undoable
    def connectToDestinationTargetCallback(self, treeWidgetSourceTargets, treeWidgetDestinationTargets):
        """
        Connect source alias to destination alias
        """
        sourceSelectedItems = treeWidgetSourceTargets.selectedItems()
        destSelectedItems = treeWidgetDestinationTargets.selectedItems()
        if len(sourceSelectedItems) == 1 and len(destSelectedItems):
            sourceSelectedItem = sourceSelectedItems[0]
            if (self.isTreeWidgetSelectionType(treeWidgetSourceTargets, selectionType='alias') and
               self.isTreeWidgetSelectionType(treeWidgetDestinationTargets, selectionType='alias')):
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(sourceSelectedItem)
                sourceBlendShapeNode = infos[0]
                sourceAlias = infos[2][0]

                destAliases = []
                for destSelectedItem in destSelectedItems:
                    infos = self.getBlendShapeTreeWidgetItemSelectionInfos(destSelectedItem)
                    destBlendShapeNode = infos[0]
                    destAliases.append(infos[2][0])

                blendShapeLib.connectAlias(sourceBlendShapeNode, destBlendShapeNode, sourceAlias, destAliases, force=False)

                self.refreshBlendShapeTreeListCallback(sourceBlendShapeNode, self.treeWidgetSourceTargets)
                self.refreshBlendShapeTreeListCallback(destBlendShapeNode, self.treeWidgetDestinationTargets)

    @undoable
    def disconnectTargetCallback(self, treeWidgetTargets, otherTreeWidgetTargets, source=True, destination=False):
        """
        disconnect input/output alias
        :param treeWidgetTargets: The treeWidget to operate on
        :param otherTreeWidgetTargets: The other treeWidget to refresh
        :param source: True disconnect upstream connection
        :param destination: True disconnect downstream connections
        """
        selectedItems = treeWidgetTargets.selectedItems()
        if selectedItems:
            if self.isTreeWidgetSelectionType(treeWidgetTargets, selectionType='alias'):
                aliases = []
                for selectedItem in selectedItems:
                    infos = self.getBlendShapeTreeWidgetItemSelectionInfos(selectedItem)
                    blendShapeNode = infos[0]
                    aliases.append(infos[2][0])

                    blendShapeLib.disconnectAlias(blendShapeNode, aliases, source, destination, force=False)

                self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidgetTargets)

                if otherTreeWidgetTargets.topLevelItemCount():
                    topLevelItem = otherTreeWidgetTargets.topLevelItem(0)
                    otherBlendShapeNode = topLevelItem.text(0)
                    self.refreshBlendShapeTreeListCallback(otherBlendShapeNode, otherTreeWidgetTargets)

    def renameItem(self, treeWidgetItem):
        '''
        Rename the selected item in the treeWidget
        '''
        treeWidget = treeWidgetItem.treeWidget()
        currentColumn = treeWidget.currentColumn()
        print currentColumn

        infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
        blendShapeNode = infos[0]
        oldName = treeWidgetItem.text(currentColumn)

        if currentColumn == 2:  # Alias
            promptTitle = 'New Alias Name'
            inputTargetGroupIndex = infos[2][1]
            result = cmds.promptDialog(title=promptTitle, message='New Name: ', text=oldName, button=('OK', 'Cancel'), defaultButton='OK', cancelButton='Cancel', dismissString='Cancel')
            if result == 'OK':
                newAliasName = cmds.promptDialog(query=True, text=True)
                try:
                    plug = '{0}.weight[{1}]'.format(blendShapeNode, inputTargetGroupIndex)
                    cmds.aliasAttr(newAliasName, plug)
                    self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)
                except:
                    raise
        elif cmds.objExists(oldName):
            if currentColumn == 0:  # BlendShape
                promptTitle = 'New BlendShape Name'
                result = cmds.promptDialog(title=promptTitle, message='New Name: ', text=oldName, button=('OK', 'Cancel'), defaultButton='OK', cancelButton='Cancel', dismissString='Cancel')
                if result == 'OK':
                    newName = cmds.promptDialog(query=True, text=True)
                    try:
                        blendShapeNode = cmds.rename(oldName, newName)
                        treeWidgetItem.setText(currentColumn, blendShapeNode)
                        self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)
                        self.lineEditBlendShapeSource.setText(blendShapeNode)
                    except:
                        raise
            else:
                if currentColumn == 1:  # Output geometry
                    promptTitle = 'New Output Geometry Name'
                elif currentColumn == 3:  # target
                    promptTitle = 'New Target Name'
                elif currentColumn == 4:  # inbetween
                    promptTitle = 'New Inbetween Name'

                oldTransformName = dagLib.getFirstTransform(oldName)
                result = cmds.confirmDialog(button=('OK', 'No'), cancelButton='No', defaultButton='Ok', dismissString='No', icon='question', message='Rename the transform too?', messageAlign='center')
                if result == 'OK':
                    result = cmds.promptDialog(title=promptTitle, message='New Name: ', text=oldTransformName, button=('OK', 'Cancel'), defaultButton='OK', cancelButton='Cancel', dismissString='Cancel')
                    if result == 'OK':
                        try:
                            newTransformName = cmds.promptDialog(query=True, text=True)
                            newTransformName = cmds.rename(oldTransformName, newTransformName)
                            newShapeName = dagLib.getFirstShape(newTransformName)
                            treeWidgetItem.setText(currentColumn, newShapeName)
                            self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)
                        except:
                            raise
                else:
                    result = cmds.promptDialog(title=promptTitle, message='New Name: ', text=oldName, button=('OK', 'Cancel'), defaultButton='OK', cancelButton='Cancel', dismissString='Cancel')
                    if result == 'OK':
                        newShapeName = cmds.promptDialog(query=True, text=True)
                        try:
                            newShapeName = cmds.rename(oldName, newShapeName)
                            treeWidgetItem.setText(currentColumn, newShapeName)
                            self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)
                        except:
                            raise

    def loadBlendShape(self, sourceTreeWidget, destinationTreeWidget):
        '''
        '''
        treeWidgetItemList = sourceTreeWidget.selectedItems()
        if treeWidgetItemList:
            for treeWidgetItem in treeWidgetItemList:
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'blendShape':
                    infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                    blendShapeNode = infos[0]
                    if cmds.objExists(blendShapeNode):
                        res = Ressources(self.iconsPath)
                        if sourceTreeWidget is self.treeWidgetSourceTargets:
                            self.lineEditBlendShapeDestination.setText(blendShapeNode)
                            self.pushButtonRefreshDestinationBlendShape.setIcon(res.icon('refreshEnable'))
                            self.pushButtonRefreshDestinationBlendShape.setEnabled(True)
                        elif sourceTreeWidget is self.treeWidgetDestinationTargets:
                            self.lineEditBlendShapeSource.setText(blendShapeNode)
                            self.pushButtonRefreshSourceBlendShape.setIcon(res.icon('refreshEnable'))
                            self.pushButtonRefreshSourceBlendShape.setEnabled(True)

                        self.refreshBlendShapeTreeListCallback(blendShapeNode, destinationTreeWidget)

    def selectObjectCallback(self, lineEdit, objectType='dagNode'):
        '''
        Generic function to retreive an object selection, store it on a lineEdit and save it in an optionVar
        '''
        lineEditName = self.retreiveAttributeSID(lineEdit)
        oVar = lineEditName + 'OptionVar'
        selection = cmds.ls(sl=True, typ=objectType)
        if selection:
            lineEdit.setText(selection[-1])
            cmds.optionVar(sv=(oVar, selection[-1]))
        else:
            lineEdit.setText('')
            cmds.optionVar(sv=(oVar, ''))

    def clearBlendShapeTreeList(self, *args):
        '''
        '''
        print args
        lineEdit = args[0]
        treeWidget = args[1]
        lineEdit.setText('')
        treeWidget.clear()

    def selectBlendShapeCallback(self, lineEdit, treeWidget, refreshButton):
        '''
        Function to fill lineEdit and treeWidget with blendShape infos
        '''
        selection = cmds.ls(sl=True, typ='blendShape') or []
        if not selection:
            selection = cmds.ls(sl=True) or []
            if not selection:
                lineEdit.setText('')
                treeWidget.clear()
                cmds.warning('[selectBlendShapeCallback] Select a blendShape or an object with a blendShape in its history')
                return
            objectShape = dagLib.getFirstShape(selection[-1])
            selection = dgLib.getPrunedTypedConnected('blendShape', objectShape, False, True, False, 'dagNode', -1, False)

        # treeWidgetName = self.retreiveAttributeSID(treeWidget)
        res = Ressources(self.iconsPath)
        if selection:
            blendShapeNode = selection[-1]
            lineEdit.setText(blendShapeNode)
            self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)
            refreshButton.setIcon(res.icon('refreshEnable'))
            refreshButton.setEnabled(True)
        else:
            refreshButton.setIcon(res.icon('refreshDisable'))
            refreshButton.setEnabled(False)

            lineEdit.setText('')
            treeWidget.clear()

    def refreshBlendShapeCallback(self, lineEdit, treeWidget, refreshButton):
        '''
        '''
        blendShapeNode = lineEdit.text()
        if cmds.objExists(blendShapeNode):
            self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)
        else:
            lineEdit.setText('')
            treeWidget.clear()
            res = Ressources(self.iconsPath)
            size = QSize(12, 12)
            refreshButton.setIcon(res.icon('refreshDisable'))
            refreshButton.SetIconSize(size)
            refreshButton.setEnabled(False)

    @undoable
    def generateHeadCallback(self):
        '''
        Create a cut head and a body + head with compatible vtx indexation
        '''
        geoHeadGroupName = self.lineEditHeadGroup.text()
        fixGeoBefore = False
        if Qt.Checked == self.checkBoxFixGeometry.checkState():
            fixGeoBefore = True

        shapeTools.doCreateHeadGroup(geoHeadGroupName, fixGeoBefore)

    def loadSceneCallback(self, namespace, lineEdit, mode='open', groupReference=False, groupName='', newScene=True):
        '''
        callback to load or reference a scene
        '''
        lineEditName = self.retreiveAttributeSID(lineEdit)
        oVar = lineEditName + 'OptionVar'

        if cmds.optionVar(exists=oVar):
            targetsFile = cmds.optionVar(query=oVar)
            targetsFilePath = path.dirname(targetsFile)
        else:
            targetsFilePath = cmds.internalVar(userWorkspaceDir=True)

        multipleFilters = "Maya Files (*.ma *.mb);;Maya ASCII (*.ma);;Maya Binary (*.mb);;All Files (*.*)"
        files = cmds.fileDialog2(caption='Choose File', startingDirectory=targetsFilePath, fileFilter=multipleFilters, selectFileFilter='ma', fileMode=1, dialogStyle=2, okCaption=mode)
        if files:
            lineEdit.setText(files[0])
            cmds.optionVar(stringValue=(oVar, lineEdit.text()))
            result = 'Yes'
            if cmds.file(query=True, modified=True) and newScene:
                result = cmds.confirmDialog(title='Confirm', message='The current Scene has been modified.\nThe modifications will be lost\nAre you sure?', button=['Yes', 'No'], defaultButton='No', cancelButton='No', dismissString='No')
            if result == 'Yes':
                if newScene:
                    cmds.file(new=True, force=True)
                if mode == 'open':
                    cmds.file(files[0], open=True)
                if mode == 'import':
                    if nameLib.isValidObjectName(namespace):
                        if groupReference is True and nameLib.isValidObjectName(groupName):
                            cmds.file(files[0], i=True, namespace=namespace, groupReference=True, groupName=groupName)
                        else:
                            cmds.file(files[0], i=True, namespace=namespace)
                    else:
                        if groupReference is True and nameLib.isValidObjectName(groupName):
                            cmds.file(files[0], i=True, dns=True, groupReference=True, groupName=groupName)
                        else:
                            cmds.file(files[0], i=True, dns=True)
                elif mode == 'reference':
                    if nameLib.isValidObjectName(namespace):
                        if groupReference is True and nameLib.isValidObjectName(groupName):
                            cmds.file(files[0], reference=True, namespace=namespace, groupReference=True, groupName=groupName)
                        else:
                            cmds.file(files[0], reference=True, namespace=namespace)
                    else:
                        if groupReference is True and nameLib.isValidObjectName(groupName):
                            cmds.file(files[0], reference=True, dns=True, groupReference=True, groupName=groupName)
                        else:
                            cmds.file(files[0], reference=True, dns=True)

    def importSceneCallback(self, lineEditFile, lineEditNamespace=None, mode='reference', groupReference=False, lineEditGroupName=None, newScene=True):
        """
        Import / reference a scene
        :param lineEditNamespace: The lineEdit where the namespace is stored
        :param lineEditFile: The lineEdit where the file will be stored
        :param mode: import, reference, open
        :param groupReference: if import
        :param lineEditFileGroupName:
        """
        if isinstance(lineEditFile, QLineEdit):
            namespace = ''
            if isinstance(lineEditNamespace, QLineEdit):
                namespace = lineEditNamespace.text()

            groupName = ''
            if mode == 'reference' or mode == 'import':
                if groupReference and isinstance(lineEditGroupName, QLineEdit):
                    groupName = lineEditGroupName.text()

            self.loadSceneCallback(namespace=namespace, lineEdit=lineEditFile, mode=mode, groupReference=groupReference, groupName=groupName, newScene=newScene)

    @undoable
    def generateTargetSceneCallback(self):
        '''
        '''
        geoHeadGroup = self.lineEditTrgtHeadGroup.text()
        geoHead = self.lineEditHeadObject.text()
        bodyHead = self.lineEditBodyObject.text()
        separationFilename = self.lineEditFacialSeparationFile.text()
        targetsGroupBaseName = self.lineEditTargetsGroupBaseName.text()
        removeReference = self.checkBoxRemoveReference.isChecked()
        items = [str(self.listWidgetItems.item(i).text()) for i in range(self.listWidgetItems.count())]
        combineItems = self.checkBoxCombineItems.isChecked()
        if not items:
            items = None
        shapeTools.createFacialTargetsScene(geoHeadGroup, geoHead, bodyHead, separationFilename, targetsGroupBaseName=targetsGroupBaseName, items=items, combineItems=combineItems, removeReference=removeReference, verbose=False)

    def addObjectsToListWidgetCallback(self, listWidget):
        '''
        Add parts callback, add objects that will be locally wrap to automatically generate shapes
        '''
        meshes = cmds.filterExpand(ex=True, sm=12) or []
        if meshes:
            self.addItemsToListWidget(listWidget, meshes)

    def removeObjectFromListWidgetCallback(self, listWidget):
        '''
        Remove parts callback
        '''
        items = listWidget.selectedItems()
        if items:
            self.removeItemsFromListWidget(listWidget, items)

    def addNodeToListWidgetCallback(self, listWidget, types, allowDuplicates=False):
        '''
        Add objects to a list widget
        '''
        sel = cmds.ls(sl=True) or []
        if sel:
            if types and isinstance(types, (tuple, list)):
                sel = cmds.ls(sel, type=types) or []

            self.addItemsToListWidget(listWidget, sel, allowDuplicates=allowDuplicates)

    @undoable
    def locallyWrapPartsCallback(self):
        '''
        '''
        wrapper = self.lineEditWrapperObject.text()
        items = self.getItemsFromListWidget(self.listWidgetWrappedParts)
        shapeTools.locallyWrapItems(wrapper, items, falloffMode=1, onlyOneBase=True)

    @undoable
    def generateSeparationSceneCallback(self):
        '''
        '''
        headObject = self.lineEditSepHeadObject.text()
        objectToSeparate = self.lineEditSepObject.text()
        targetGroup = self.lineEditSepTargetGroup.text()
        otherObjects = self.getItemsFromListWidget(self.listWidgetOtherObjects)
        if not otherObjects:
            otherObjects = None
        shapesDescriptionFile = self.lineEditFacialSeparationFile.text()
        referenceGroupName = self.lineEditTargetsGroupName.text()
        separationGroupBaseName = self.lineEditSeparationGroupBaseName.text()

        shapeTools.createSeparationScene(headObject, objectToSeparate, targetGroup, shapesDescriptionFile, referenceGroupName, separationGroupBaseName, otherObjects, verbose=False)

    def isBaseObjectInTreeWidget(self, name, treeWidget):
        '''
        '''
        inTreeWidget = False
        count = treeWidget.topLevelItemCount()
        for index in xrange(count):
            treeWidgetItem = treeWidget.topLevelItem(index)
            text = treeWidgetItem.text(0)
            if name == text:
                inTreeWidget = True
                break

        return inTreeWidget

    def addBaseObjectsToTreeWidget(self, treeWidget):
        '''
        '''
        meshes = cmds.filterExpand(ex=True, sm=12) or []
        for mesh in meshes:
            if mesh not in self.spins:
                item = QTreeWidgetItem(treeWidget)  # Create a new item
                item.setText(0, mesh)
                item.setToolTip(0, ('{0} will be separated'.format(mesh)))
                item.setText(1, 'Check Size')
                item.setCheckState(1, Qt.Unchecked)
                item.setToolTip(1, "If the difference between the neutral's bounding box and the target's bounding box is checked")

                spinBox = QDoubleSpinBox()
                spinBox.setToolTip('The tolerance between Neutral and target')
                spinBox.setDecimals(3)
                spinBox.setValue(0.010)
                spinBox.setSingleStep(0.001)
                treeWidget.setItemWidget(item, 2, spinBox)

                item.setText(3, 'Accurate Check')
                item.setCheckState(3, Qt.Unchecked)
                item.setToolTip(3, "The accurate check is performed directly on the vertices positions")

                self.spins[mesh] = spinBox

    def removeBaseObjectsToTreeWidget(self, treeWidget):
        '''
        '''
        selectedItems = treeWidget.selectedItems()
        if selectedItems:
            for item in selectedItems:
                text = item.text(0)
                del self.spins[text]
                index = treeWidget.indexOfTopLevelItem(item)
                treeWidget.takeTopLevelItem(index)

    @undoable
    def generateSeparationCallback(self):
        '''
        '''
        headObject = self.lineEditNeutralObject.text()
        targetsBaseName = self.lineEditTargetsBaseName.text()
        shapesDescriptionFile = self.lineEditFacialSeparationFile.text()
        forceGroup = True if self.checkBoxForceGroup.checkState() == Qt.Checked else False
        count = self.treeWidgetBaseObjects.topLevelItemCount()
        for index in xrange(count):
            treeWidgetItem = self.treeWidgetBaseObjects.topLevelItem(index)
            baseObject = treeWidgetItem.text(0)
            baseName = nameLib.NameParser(baseObject).getBaseName()
            index = nameLib.NameParser(baseObject).getNameIndex()
            if index:
                baseName += index
            locSuffix = nameLib.NameParser(baseObject).getNameSuffix()
            separator = nameLib.NameParser.getTokensSeparator()
            separationGroup = self.lineEditSeparationGroupBaseName.text() + separator + baseName
            if locSuffix != '':
                separationGroup += separator + locSuffix

            separationGroup = separationGroup.upper()

            checkBoundingBox = True if treeWidgetItem.checkState(1) == Qt.Checked else False

            boundingBoxTol = self.treeWidgetBaseObjects.itemWidget(treeWidgetItem, 2).value()

            accurateCheck = True if treeWidgetItem.checkState(3) == Qt.Checked else False

            shapeTools.separateScene(headObject, baseObject, separationGroup, shapesDescriptionFile, targetsBaseName, checkBoundingBox, boundingBoxTol, accurateCheck, forceGroup, verbose=False)

    def refreshBlendShapeTreeListCallback(self, blendShapeNode, treeWidget):
        '''
        Fill a Qt treeList widget with a blendShape node targets
        '''
        if cmds.objExists(blendShapeNode) and cmds.nodeType(blendShapeNode) == 'blendShape':
            # Before clear, store the expanded state of the items
            #
            it = QTreeWidgetItemIterator(treeWidget)
            expandState = {}
            selectedState = {}
            while it.value():
                item = it.value()
                i = 0
                text = None
                for j in xrange(item.columnCount()):
                    text = item.text(j)
                    if text:
                        break
                expandState[text] = item.isExpanded()
                if text in selectedState:
                    selected = selectedState[text]
                    if not selected:
                        selectedState[text] = item.isSelected()
                else:
                    selectedState[text] = item.isSelected()
                it.next()

            res = Ressources(self.iconsPath)
            # print(expandState)
            # Clear the tree
            #
            treeWidget.clear()
            # Create the top level item, blendShape
            #
            blendShapeTreeItem = QTreeWidgetItem(treeWidget)
            blendShapeTreeItem.setText(0, blendShapeNode)
            blendShapeIcon = res.icon('blendShape')
            blendShapeTreeItem.setIcon(0, blendShapeIcon)
            # Restore state
            #
            if blendShapeNode in expandState:
                blendShapeTreeItem.setExpanded(expandState[blendShapeNode])
            if blendShapeNode in selectedState:
                blendShapeTreeItem.setSelected(selectedState[blendShapeNode])

            inputTargetPlug = '{0}.inputTarget'.format(blendShapeNode)
            # outputGeometryPlug = '{0}.outputGeometry'.format(blendShapeNode)
            # outputGeometryIndexes = cmds.getAttr(outputGeometryPlug, multiIndices=True) or []
            deformedGeometries = cmds.blendShape(blendShapeNode, query=True, geometry=True)
            geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True) or []
            for idx, outputGeometryIndex in enumerate(geometryIndices):
                # retreive the name of the input geometry
                #
                outputGeometryShape = deformedGeometries[idx]
                # Create the top level item, inputTarget
                #
                outputGeometryTreeItem = QTreeWidgetItem(blendShapeTreeItem)
                treeWidget.expandItem(blendShapeTreeItem)
                outputGeometryTreeItem.setText(1, outputGeometryShape)
                geometryIcon = res.icon('geometry')
                outputGeometryTreeItem.setIcon(1, geometryIcon)
                # Restore state
                #
                if outputGeometryShape in expandState:
                    outputGeometryTreeItem.setExpanded(expandState[outputGeometryShape])
                if outputGeometryShape in selectedState:
                    outputGeometryTreeItem.setSelected(selectedState[outputGeometryShape])

                inputTargetPlug = '{0}.inputTarget'.format(blendShapeNode)
                inputTargetIndexes = cmds.getAttr(inputTargetPlug, multiIndices=True) or []
                if inputTargetIndexes:
                    inputTargetGroupPlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, outputGeometryIndex)
                    inputTargetGroupIndexes = cmds.getAttr(inputTargetGroupPlug, multiIndices=True) or []
                    for i, inputTargetGroupIndex in enumerate(inputTargetGroupIndexes):
                        # here add a test because after an undo some indexes could be present on inputTargetGroup, but with the inputTargetItem multi empty
                        #
                        inputTargetItemPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem'.format(blendShapeNode, outputGeometryIndex, inputTargetGroupIndex)
                        inputTargetItemIndexes = cmds.getAttr(inputTargetItemPlug, multiIndices=True) or []
                        if not inputTargetItemIndexes:
                            continue

                        weightAttr = 'weight[{0}]'.format(inputTargetGroupIndex)
                        aliasName = blendShapeLib.getAliasAttrFromWeightAttr(blendShapeNode, weightAttr)
                        # Create the second level item, name of the alias attribute
                        #
                        aliasTreeItem = QTreeWidgetItem(outputGeometryTreeItem)
                        treeWidget.expandItem(outputGeometryTreeItem)
                        aliasTreeItem.setText(2, aliasName)
                        # Check the connections
                        #
                        plug = '{0}.{1}'.format(blendShapeNode, aliasName)
                        icons = {0: 'noConnections', 1: 'input', 2: 'output', 3: 'input_output'}
                        side = 0
                        if cmds.listConnections(plug, source=True, destination=False, scn=True) or None:
                            side += 1
                        if cmds.listConnections(plug, source=False, destination=True, scn=True) or None:
                            side += 2

                        aliasIcon = res.icon(icons[side])
                        aliasTreeItem.setIcon(2, aliasIcon)
                        # Restore state
                        #
                        if aliasName in expandState:
                            aliasTreeItem.setExpanded(expandState[aliasName])
                        if aliasName in selectedState:
                            aliasTreeItem.setSelected(selectedState[aliasName])

                        # following lines moved at the beginning of the loop to test the validity of the inputTargetGroup index
                        # inputTargetItemPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem'.format(blendShapeNode, outputGeometryIndex, inputTargetGroupIndex)
                        # inputTargetItemIndexes = cmds.getAttr(inputTargetItemPlug, multiIndices=True) or []
                        inputTargetItemIndexes = sorted(inputTargetItemIndexes, reverse=True)
                        # Create the third level item, name of the final target
                        #
                        for j, inputTargetItemIndex in enumerate(inputTargetItemIndexes):
                            weight = (inputTargetItemIndex - 5000) / 1000.0
                            inputGeomTargetplug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, outputGeometryIndex, inputTargetGroupIndex, inputTargetItemIndex)
                            inputGeomTarget = cmds.connectionInfo(inputGeomTargetplug, sfd=True)
                            targetName = 'n/a'
                            if cmds.objExists(inputGeomTarget):
                                targetName = attributeLib.nodeFromPlug(inputGeomTarget)

                            if j == 0:
                                aliasTreeItem.setText(3, targetName)
                                aliasTreeItem.setText(5, str(weight))
                                currentValue = cmds.getAttr('{0}.{1}'.format(blendShapeNode, aliasName))
                                aliasTreeItem.setText(6, (str(100.0 * round(currentValue, 3)) + '%'))
                            else:
                                # Create the forth level item, name of the inbetween target
                                #
                                inbetweenTreeItem = QTreeWidgetItem(aliasTreeItem)
                                inbetweenTreeItem.setText(4, targetName)
                                inbetweenTreeItem.setText(5, str(weight))
                                # Restore state
                                #
                                if targetName in expandState:
                                    inbetweenTreeItem.setExpanded(expandState[targetName])
                                if targetName in selectedState:
                                    inbetweenTreeItem.setSelected(selectedState[targetName])

                            aliasTreeItem.setText(4, str(j))
                        outputGeometryTreeItem.setText(2, str(i + 1))
                blendShapeTreeItem.setText(1, str(len(geometryIndices)))
            self.selectionBasedEnabler(treeWidget)

            columnCount = treeWidget.columnCount()
            for i in range(columnCount):
                treeWidget.resizeColumnToContents(i)
                width = treeWidget.columnWidth(i)
                treeWidget.setColumnWidth(i, (width + 10))

        else:
            raise ValueError('[refreshBlendShapeTreeListCallback] Invalid node supplied {0}'.format(blendShapeNode))

        # self.widgetInbetweens.setEnabled(False)
        # self.widgetMoveWeight.setEnabled(False)

    def isSliderAlreadyExist(self, blendShapeNode, sliderName, treeWidgetItem):
        '''
        '''
        sliderAlreadyExist = False
        if len(self.sliders):
            for slider in self.sliders:
                otherSliderName = slider.sliderName
                otherOppositeSliderName = slider.oppositeSliderName
                otherBlendShapeNode = slider.blendShapeNode
                if (otherSliderName == sliderName or otherOppositeSliderName == sliderName) and otherBlendShapeNode == blendShapeNode:
                    sliderAlreadyExist = True
                    break
        return sliderAlreadyExist

    def updateSameSliders(self, treeWidget, slider):
        '''
        '''
        blendShapeNodeItem = treeWidget.topLevelItem(0)  # the blendShape item
        inputTargetsItemCount = blendShapeNodeItem.childCount()
        for inputTargetItemIdx in range(inputTargetsItemCount):
            inputTargetsItem = blendShapeNodeItem.child(inputTargetItemIdx)
            targetsItemCount = inputTargetsItem.childCount()
            for targetItemIdx in range(targetsItemCount):
                targetItem = inputTargetsItem.child(targetItemIdx)
                otherSliderName = targetItem.text(2)
                if otherSliderName == slider.sliderName:
                    targetItem.setText(6, '{0}%'.format(round(cmds.getAttr(slider.plug), 2) * 100))
                if otherSliderName == slider.oppositeSliderName:
                    targetItem.setText(6, '{0}%'.format(round(cmds.getAttr(slider.oppositePlug), 2) * 100))

    def activateCopyTargetWeightsButton(self):
        '''
        '''
        blendShapeDest = self.lineEditBlendShapeDestination.text()
        if blendShapeDest and cmds.objExists(blendShapeDest):
            if self.isTreeWidgetSelectionType(self.treeWidgetDestinationTargets, 'alias'):
                self.pushButtonNormalizeTargetWeights.setEnabled(True)
                self.doubleSpinBoxNorm.setEnabled(True)
                self.checkBoxNormBelow.setEnabled(True)
                self.checkBoxNormAbove.setEnabled(True)
                treeWidgetItemList = self.treeWidgetDestinationTargets.selectedItems()
                if len(treeWidgetItemList) == 1:
                    self.pushButtonCopyTargetWeights.setEnabled(True)

    def selectionBasedEnabler(self, treeWidget):
        '''
        Procedure that will enable disable shapeTools based on the treeWidgetItem selection
        '''
        # enabling everything to start
        #
        self.pushButtonBuildMirrorMap.setEnabled(False)
        self.doubleSpinBoxPositionTolerance.setEnabled(False)
        self.comboBoxMirrorMapAxe.setEnabled(False)

        self.pushButtonCreateBlendShape.setEnabled(True)
        self.comboBoxDeformationOrder.setEnabled(True)

        self.pushButtonDeleteBlendShape.setEnabled(False)
        self.checkBoxDeleteShapes.setEnabled(False)

        self.pushButtonAddGeometry.setEnabled(False)
        self.pushButtonRemoveGeometry.setEnabled(False)

        self.pushButtonPruneBlendShape.setEnabled(False)

        self.pushButtonAddShape.setEnabled(False)
        self.checkBoxAddInBetween.setEnabled(False)
        self.doubleSpinBoxInbetweenWeight.setEnabled(False)

        self.pushButtonMoveShape.setEnabled(False)
        self.doubleSpinBoxNewWeight.setEnabled(False)

        self.pushButtonRemoveShape.setEnabled(False)
        self.pushButtonSwapShape.setEnabled(False)

        self.pushButtonDeleteShape.setEnabled(False)
        self.pushButtonRegenerateShapes.setEnabled(False)
        self.widgetRegenerateOptions.setEnabled(False)

        self.pushButtonMirrorShape.setEnabled(False)
        self.pushButtonFlipShape.setEnabled(False)

        self.pushButtonDuplicateShape.setEnabled(False)
        self.checkBoxDuplicateBaseShape.setEnabled(False)

        self.pushButtonRegenerateShapes.setEnabled(False)
        self.pushButtonBakeTopology.setEnabled(False)

        self.pushButtonSelectMoved.setEnabled(False)
        self.doubleSpinBoxMovedTolerance.setEnabled(False)

        self.pushButtonExtractShapeXYZ.setEnabled(False)

        # Weight tools
        #
        self.pushButtonPaintBlendShapeWeightsTool.setEnabled(False)
        if self.paintBlendShapeWeightsTool is not None:
            self.paintBlendShapeWeightsTool.setEnabled(False)

        self.pushButtonSelectTargetWeightedVertices.setEnabled(False)
        self.checkBoxSelectionInverse.setEnabled(False)
        self.doubleSpinBoxSelectionThreshold.setEnabled(False)
        self.pushButtonCopyTargetWeights.setEnabled(False)
        self.pushButtonReverseTargetWeights.setEnabled(False)
        self.checkBoxReRange.setEnabled(False)
        self.pushButtonMirrorTargetWeights.setEnabled(False)
        self.pushButtonFlipTargetWeights.setEnabled(False)
        self.pushButtonNormalizeTargetWeights.setEnabled(False)
        self.doubleSpinBoxNorm.setEnabled(False)
        self.checkBoxNormBelow.setEnabled(False)
        self.checkBoxNormAbove.setEnabled(False)
        self.pushButtonPruneTargetWeights.setEnabled(False)
        self.doubleSpinBoxPruneThreshold.setEnabled(False)
        self.pushButtonSetTargetWeights.setEnabled(False)
        self.doubleSpinBoxWeightValue.setEnabled(False)

        treeWidgetItemList = treeWidget.selectedItems()
        if len(treeWidgetItemList) == 1:
            treeWidgetItem = treeWidgetItemList[-1]
            if self.treeWidgetItemSelectionType(treeWidgetItem) == 'blendShape':
                self.pushButtonDeleteBlendShape.setEnabled(True)
                self.checkBoxDeleteShapes.setEnabled(True)
                self.pushButtonAddGeometry.setEnabled(True)
                self.pushButtonPruneBlendShape.setEnabled(True)
                self.pushButtonRegenerateShapes.setEnabled(True)
                self.widgetRegenerateOptions.setEnabled(True)
            elif self.treeWidgetItemSelectionType(treeWidgetItem) == 'inputTarget':
                self.pushButtonBuildMirrorMap.setEnabled(True)
                self.doubleSpinBoxPositionTolerance.setEnabled(True)
                self.comboBoxMirrorMapAxe.setEnabled(True)

                self.pushButtonRemoveGeometry.setEnabled(True)
                self.pushButtonBakeTopology.setEnabled(True)
                self.pushButtonAddShape.setEnabled(True)
                self.pushButtonDuplicateShape.setEnabled(True)
                self.checkBoxDuplicateBaseShape.setEnabled(True)
                self.pushButtonSelectMoved.setEnabled(False)
                self.doubleSpinBoxMovedTolerance.setEnabled(False)
            elif self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias' or self.treeWidgetItemSelectionType(treeWidgetItem) == 'inbetween':
                self.pushButtonBuildMirrorMap.setEnabled(True)
                self.doubleSpinBoxPositionTolerance.setEnabled(True)
                self.comboBoxMirrorMapAxe.setEnabled(True)

                self.pushButtonAddShape.setEnabled(True)
                self.checkBoxAddInBetween.setEnabled(True)
                self.doubleSpinBoxInbetweenWeight.setEnabled(True)

                self.pushButtonMoveShape.setEnabled(True)
                self.doubleSpinBoxNewWeight.setEnabled(True)

                self.pushButtonRemoveShape.setEnabled(True)
                self.pushButtonSwapShape.setEnabled(True)

                self.pushButtonDeleteShape.setEnabled(True)
                self.pushButtonRegenerateShapes.setEnabled(True)
                self.widgetRegenerateOptions.setEnabled(True)

                self.pushButtonMirrorShape.setEnabled(True)
                self.pushButtonFlipShape.setEnabled(True)

                self.pushButtonExtractShapeXYZ.setEnabled(True)

                self.pushButtonSelectMoved.setEnabled(True)
                self.doubleSpinBoxMovedTolerance.setEnabled(True)

                self.pushButtonDuplicateShape.setEnabled(True)
                self.checkBoxDuplicateBaseShape.setEnabled(True)

                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                    self.pushButtonPaintBlendShapeWeightsTool.setEnabled(True)
                    if self.paintBlendShapeWeightsTool is not None:
                        self.paintBlendShapeWeightsTool.setEnabled(True)

                self.pushButtonSelectTargetWeightedVertices.setEnabled(True)
                self.doubleSpinBoxSelectionThreshold.setEnabled(True)
                self.checkBoxSelectionInverse.setEnabled(True)
                # special case, multi activation method
                #
                self.activateCopyTargetWeightsButton()
                self.pushButtonReverseTargetWeights.setEnabled(True)
                self.checkBoxReRange.setEnabled(True)
                self.pushButtonMirrorTargetWeights.setEnabled(True)
                self.pushButtonFlipTargetWeights.setEnabled(True)
                self.pushButtonNormalizeTargetWeights.setEnabled(False)
                self.pushButtonPruneTargetWeights.setEnabled(True)
                self.doubleSpinBoxPruneThreshold.setEnabled(True)
                self.pushButtonSetTargetWeights.setEnabled(True)
                self.doubleSpinBoxWeightValue.setEnabled(True)
        elif len(treeWidgetItemList) == 2:
            treeWidgetItem1 = treeWidgetItemList[0]
            treeWidgetItem2 = treeWidgetItemList[1]
            if self.treeWidgetItemSelectionType(treeWidgetItem1) == 'inputTarget' and self.treeWidgetItemSelectionType(treeWidgetItem2) == 'inputTarget':
                self.pushButtonRemoveGeometry.setEnabled(True)
            elif (self.treeWidgetItemSelectionType(treeWidgetItem1) == 'alias' and self.treeWidgetItemSelectionType(treeWidgetItem2) == 'alias') or \
                 (self.treeWidgetItemSelectionType(treeWidgetItem1) == 'alias' and self.treeWidgetItemSelectionType(treeWidgetItem2) == 'inbetween') or \
                 (self.treeWidgetItemSelectionType(treeWidgetItem1) == 'inbetween' and self.treeWidgetItemSelectionType(treeWidgetItem2) == 'alias') or \
                 (self.treeWidgetItemSelectionType(treeWidgetItem1) == 'inbetween' and self.treeWidgetItemSelectionType(treeWidgetItem2) == 'inbetween'):

                self.pushButtonRemoveShape.setEnabled(True)
                self.pushButtonSwapShape.setEnabled(True)

                self.pushButtonDuplicateShape.setEnabled(True)
                self.checkBoxDuplicateBaseShape.setEnabled(True)

                self.pushButtonExtractShapeXYZ.setEnabled(True)
                self.pushButtonSelectMoved.setEnabled(True)
                self.doubleSpinBoxMovedTolerance.setEnabled(True)

                self.pushButtonDeleteShape.setEnabled(True)
                self.pushButtonRegenerateShapes.setEnabled(True)
                self.widgetRegenerateOptions.setEnabled(True)

                self.pushButtonSetTargetWeights.setEnabled(True)
                self.doubleSpinBoxWeightValue.setEnabled(True)
                if (self.treeWidgetItemSelectionType(treeWidgetItem1) == 'alias' and self.treeWidgetItemSelectionType(treeWidgetItem2) == 'alias'):
                    self.pushButtonNormalizeTargetWeights.setEnabled(True)
                    self.doubleSpinBoxNorm.setEnabled(True)
                    self.checkBoxNormBelow.setEnabled(True)
                    self.checkBoxNormAbove.setEnabled(True)
        elif len(treeWidgetItemList) > 2:
            if self.isTreeWidgetSelectionType(treeWidget, 'inputTarget'):
                self.pushButtonBakeTopology.setEnabled(True)
                self.pushButtonRemoveGeometry.setEnabled(True)
                self.pushButtonAddShape.setEnabled(True)
                self.pushButtonDuplicateShape.setEnabled(True)
                self.checkBoxDuplicateBaseShape.setEnabled(True)
                self.pushButtonSelectMoved.setEnabled(False)
                self.doubleSpinBoxMovedTolerance.setEnabled(False)
            if self.isTreeWidgetSelectionType(treeWidget, 'alias') or self.isTreeWidgetSelectionType(treeWidget, 'inbetween'):
                self.pushButtonRemoveShape.setEnabled(True)

                self.pushButtonDuplicateShape.setEnabled(True)
                self.checkBoxDuplicateBaseShape.setEnabled(True)

                self.pushButtonExtractShapeXYZ.setEnabled(True)

                self.pushButtonSelectMoved.setEnabled(True)
                self.doubleSpinBoxMovedTolerance.setEnabled(True)

                self.pushButtonDeleteShape.setEnabled(True)
                self.pushButtonRegenerateShapes.setEnabled(True)
                self.widgetRegenerateOptions.setEnabled(True)

                self.pushButtonSetTargetWeights.setEnabled(True)
                self.doubleSpinBoxWeightValue.setEnabled(True)
                if self.isTreeWidgetSelectionType(treeWidget, 'alias'):
                    self.pushButtonNormalizeTargetWeights.setEnabled(True)
                    self.doubleSpinBoxNorm.setEnabled(True)
                    self.checkBoxNormBelow.setEnabled(True)
                    self.checkBoxNormAbove.setEnabled(True)

    def treeWidgetDestinationItemClickedCallback(self):
        '''
        '''
        self.activateCopyTargetWeightsButton()

    def treeWidgetItemClickedCallback(self, treeWidgetItem, column):
        '''
        '''
        if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias' or self.treeWidgetItemSelectionType(treeWidgetItem) == 'inbetween':  # an alias treeWidgetItem
            # treeWidget = treeWidgetItem.treeWidget()
            infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
            if infos:
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                    self.widgetInbetweens.setEnabled(True)
                else:
                    self.widgetInbetweens.setEnabled(False)

                self.widgetMoveWeight.setEnabled(True)
                # print infos
                blendShapeNode = infos[0]
                inputTargetIndex = infos[1][1]
                inputTargetGroupIndex = infos[2][1]
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                    weight = infos[2][3]
                    inputTargetItem = int(weight * 1000 + 5000)
                    # Check if we are in paint mode
                    #
                    if self.paintBlendShapeWeightsTool is not None:
                        mel.eval('artBlendShapeSelectTarget("artAttrCtx", "' + infos[2][0] + '");')

                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'inbetween':
                    weight = infos[3][1]
                    inputTargetItem = int(weight * 1000 + 5000)

                # print('{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItem))

                self.doubleSpinBoxNewWeight.setValue(weight)

            # ==================================================================
            # treeWidgetName = self.retreiveAttributeSID(treeWidget)
            # print('- ItemClicked on {0}: '.format(treeWidgetName))
            # print('Column: {0}'.format(column))
            # text = treeWidgetItem.text(column)
            # print('TreeWidgetItem text: {0}'.format(text))
            # blendShapeNode = guiLib.getTreeWidgetTopLevelItem(treeWidgetItem)
            # print('BlendShape: {0}'.format(blendShapeNode))
            # ==================================================================
        else:
            self.widgetInbetweens.setEnabled(False)
            self.widgetMoveWeight.setEnabled(False)
            infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
            if infos:
                print infos

    def cleanSlidersCallback(self):
        """
        Called each time the user clean the sliders layout
        """
        pinnedSliders = []
        for slider in self.sliders:
            if slider.isPinned():
                pinnedSliders.append(slider)
            else:
                slider.deleteLater()

        self.sliders = pinnedSliders
        if not self.sliders and self.checkBoxAutoExpand.isChecked():
            self.setCollapseState(self.toolButtonSliders, self.frameSliders, True)
            self.refreshBlendShapeSplitters(self.toolButtonSliders, self.frameSliders, self.splitterBlendShapeTools, 1)

    def treeWidgetItemSelectionChangedCallback(self, treeWidget):
        '''
        '''
        # treeWidgetName = self.retreiveAttributeSID(treeWidget)
        # print('- ItemSelectionChanged on: {0}'.format(treeWidgetName))
        treeWidgetItemList = treeWidget.selectedItems()
        # self.clearLayout(self.scrollAreaWidgetContentsSliders)
        # clear the sliders that are not pinned
        #

        pinnedSliders = []
        for slider in self.sliders:
            if slider.isPinned():
                pinnedSliders.append(slider)
            else:
                slider.deleteLater()

        self.sliders = pinnedSliders

        if not treeWidgetItemList:
            if self.checkBoxAutoExpand.isChecked():
                if not self.sliders:
                    self.setCollapseState(self.toolButtonSliders, self.frameSliders, True)
        else:
            self.selectionBasedEnabler(treeWidget)
            if self.checkBoxAutoExpand.isChecked():
                if not self.sliders:
                    self.setCollapseState(self.toolButtonSliders, self.frameSliders, False)

            if self.paintBlendShapeWeightsTool is not None:
                treeWidgetItem = treeWidgetItemList[0]  # because only one item can be selected in paint mode
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                    infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                    blendShapeNode = infos[0]
                    # reset all aliases and set the current one to it's max weight
                    #
                    blendShapeLib.setBlendShapeAliasAttrsWeight(blendShapeNode, .0)
                    plug = blendShapeNode + '.' + infos[2][0]
                    if cmds.getAttr(plug, se=True):
                        try:
                            cmds.setAttr(plug, infos[2][3])  # set to max weight
                        except:
                            cmds.warning('Unable to set plug {0}'.format(plug))
                            pass

            blendShapeNode = ''
            count = 0
            for treeWidgetItem in treeWidgetItemList:
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                    if blendShapeNode == '':
                        blendShapeNode = self.getTreeWidgetTopLevelItem(treeWidgetItem)
                    parentItem = treeWidgetItem.parent()
                    outputGeometryShape = parentItem.text(1)
                    inputTargetIndex = blendShapeLib.getBlendShapeInputIndex(blendShapeNode, outputGeometryShape)
                    sliderName = treeWidgetItem.text(2)
                    if not self.isSliderAlreadyExist(blendShapeNode, sliderName, treeWidgetItem):
                        self.sliders.append(BsSliderItem(blendShapeNode, sliderName, inputTargetIndex, self.scrollAreaWidgetContents_3, self.scrollAreaWidgetContentsSliders))
                        self.sliders[-1].func = partial(self.updateSameSliders, treeWidget, self.sliders[-1])

                    count += 1

            if not count:
                if self.checkBoxAutoExpand.isChecked():
                    if not self.sliders:
                        self.setCollapseState(self.toolButtonSliders, self.frameSliders, True)

    def treeWidgetItemSelectionType(self, treeWidgetItem):
        '''
        '''
        selectionType = None
        if treeWidgetItem.text(0) != '':  # blendShapeNode selected
            selectionType = 'blendShape'
        elif treeWidgetItem.text(0) == '' and treeWidgetItem.text(1) != '':  # inputTarget selected
            selectionType = 'inputTarget'
        elif treeWidgetItem.text(0) == '' and treeWidgetItem.text(1) == '' and treeWidgetItem.text(2) != '':  # alias/target selected
            selectionType = 'alias'
        elif treeWidgetItem.text(0) == '' and treeWidgetItem.text(1) == '' and treeWidgetItem.text(2) == '' and treeWidgetItem.text(3) == '' and treeWidgetItem.text(4) != '':  # inbetween selected
            selectionType = 'inbetween'

        return selectionType

    def isTreeWidgetSelectionType(self, treeWidget, selectionType):
        '''
        '''
        validSelectionType = ['blendShape', 'inputTarget', 'alias', 'inbetween']
        if selectionType not in validSelectionType:
            raise ValueError('[isTreeWidgetSelectionType] invalid selection type "{0}" supplied'.format(selectionType))
        selectionOk = True
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            for treeWidgetItem in treeWidgetItemList:
                if self.treeWidgetItemSelectionType(treeWidgetItem) != selectionType:
                    selectionOk = False
                    break

        return selectionOk

    def getBlendShapeTreeWidgetSelectionInfos(self, treeWidget):
        '''
        '''
        infos = []
        if isinstance(treeWidget, QTreeWidget):
            treeWidgetItemList = treeWidget.selectedItems()
            for treeWidgetItem in treeWidgetItemList:
                infos.append(self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem))

        return infos

    def getBlendShapeTreeWidgetItemSelectionInfos(self, treeWidgetItem):
        '''
        TODO: support the fact that a target is not present on the inputGeomTarget
        '''
        infos = []
        if isinstance(treeWidgetItem, QTreeWidgetItem):
            if self.treeWidgetItemSelectionType(treeWidgetItem) == 'blendShape':  # blendShapeNode selected
                blendShapeNode = treeWidgetItem.text(0)

                infos.append(blendShapeNode)
            elif self.treeWidgetItemSelectionType(treeWidgetItem) == 'inputTarget':  # An inputTarget selected
                blendShapeNode = self.getTreeWidgetTopLevelItem(treeWidgetItem)

                inputTarget = treeWidgetItem.text(1)
                indexInputTarget = blendShapeLib.getBlendShapeInputIndex(blendShapeNode, inputTarget)

                infos.append(blendShapeNode)
                infos.append((inputTarget, indexInputTarget))
            elif self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':  # An alias selected
                blendShapeNode = self.getTreeWidgetTopLevelItem(treeWidgetItem)

                aliasAttr = treeWidgetItem.text(2)
                target = treeWidgetItem.text(3)
                if len(target) and target != 'n/a':
                    indexWeight = blendShapeLib.getBlendShapeAliasAttrIndex(blendShapeNode, aliasAttr)
                    targetWeight = float(treeWidgetItem.text(5))

                    parentItem = treeWidgetItem.parent()
                    inputTarget = parentItem.text(1)
                    indexInputTarget = blendShapeLib.getBlendShapeInputIndex(blendShapeNode, inputTarget)

                    infos.append(blendShapeNode)
                    infos.append((inputTarget, indexInputTarget))
                    infos.append((aliasAttr, indexWeight, target, targetWeight))
            elif self.treeWidgetItemSelectionType(treeWidgetItem) == 'inbetween':  # An inbetween selected
                blendShapeNode = self.getTreeWidgetTopLevelItem(treeWidgetItem)

                inbetweenTarget = treeWidgetItem.text(4)
                if len(inbetweenTarget) and inbetweenTarget != 'n/a':
                    inbetweenWeight = float(treeWidgetItem.text(5))

                    aliasItem = treeWidgetItem.parent()
                    aliasAttr = aliasItem.text(2)
                    target = aliasItem.text(3)
                    indexWeight = blendShapeLib.getBlendShapeAliasAttrIndex(blendShapeNode, aliasAttr)
                    targetWeight = float(aliasItem.text(5))

                    inputTargetItem = aliasItem.parent()
                    inputTarget = inputTargetItem.text(1)
                    indexInputTarget = blendShapeLib.getBlendShapeInputIndex(blendShapeNode, inputTarget)

                    infos.append(blendShapeNode)
                    infos.append((inputTarget, indexInputTarget))
                    infos.append((aliasAttr, indexWeight, target, targetWeight))
                    infos.append((inbetweenTarget, inbetweenWeight))

        return infos

    @undoable
    def deleteShapeCallback(self, treeWidget, progressBar=None):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(treeWidgetItemList))
                progressBar.setVisible(True)
            count = 0
            for treeWidgetItem in treeWidgetItemList:
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias' or self.treeWidgetItemSelectionType(treeWidgetItem) == 'inbetween':
                    infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                    if infos:
                        blendShapeNode = infos[0]
                        inputTargetIndex = infos[1][1]
                        inputTargetGroupIndex = infos[2][1]
                        if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                            weight = infos[2][3]
                        else:
                            weight = infos[3][1]

                        inputTargetItemIndex = int(weight * 1000 + 5000)
                        inputGeomTargetPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
                        outputTargetGeometryPlug = cmds.connectionInfo(inputGeomTargetPlug, sfd=True)
                        if cmds.objExists(outputTargetGeometryPlug):
                            targetShape = attributeLib.nodeFromPlug(outputTargetGeometryPlug)
                            targetTransform = dagLib.getFirstTransform(targetShape)
                            if not cmds.referenceQuery(targetTransform, isNodeReferenced=True):
                                cmds.delete(targetTransform)
                            else:
                                cmds.warning('[deleteShapeCallback] Node {0} is from a reference file, unable to delete it, the connection will be broken'.format(targetTransform))
                                cmds.disconnectAttr(outputTargetGeometryPlug, inputGeomTargetPlug)

                count += 1
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(count)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

            self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)

    @undoable
    def regenerateShapeCallback(self, treeWidget, progressBar=None):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            result = cmds.confirmDialog(title='Shape regeneration', message='Be carefull, the shape(s) will be regenerated with the current assigned weight maps, after the reconnection(s), if the shape(s) seem to have a different strength,\nthis is due to the weights, set the weights to 1.0 to be sure the shape is ok\nWould you want to continue?', button=['Yes', 'No'], defaultButton='No', cancelButton='No', dismissString='No')
            if result == 'No':
                return
            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(treeWidgetItemList))
                progressBar.setVisible(True)
            count = 0
            for treeWidgetItem in treeWidgetItemList:
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias' or self.treeWidgetItemSelectionType(treeWidgetItem) == 'inbetween':
                    blendShapeNode = self.getTreeWidgetTopLevelItem(treeWidgetItem)
                    # Because the target is probabily deleted, we can't use getBlendShapeTreeWidgetItemSelectionInfos method that will fail if there is no more input target
                    #
                    if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':  # An alias selected
                        aliasAttr = treeWidgetItem.text(2)
                        inputTargetGroupIndex = blendShapeLib.getBlendShapeAliasAttrIndex(blendShapeNode, aliasAttr)
                        weight = float(treeWidgetItem.text(5))

                        parentItem = treeWidgetItem.parent()
                        inputTarget = parentItem.text(1)
                        inputTargetIndex = blendShapeLib.getBlendShapeInputIndex(blendShapeNode, inputTarget)
                    elif self.treeWidgetItemSelectionType(treeWidgetItem) == 'inbetween':  # An inbetween selected
                        weight = float(treeWidgetItem.text(5))

                        aliasItem = treeWidgetItem.parent()
                        aliasAttr = aliasItem.text(2)
                        inputTargetGroupIndex = blendShapeLib.getBlendShapeAliasAttrIndex(blendShapeNode, aliasAttr)

                        inputTargetItem = aliasItem.parent()
                        inputTarget = inputTargetItem.text(1)
                        inputTargetIndex = blendShapeLib.getBlendShapeInputIndex(blendShapeNode, inputTarget)

                    inputTargetItemIndex = int(weight * 1000 + 5000)

                    inputGeomTargetPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
                    outputTargetGeometryPlug = cmds.connectionInfo(inputGeomTargetPlug, sfd=True)
                    if not cmds.objExists(outputTargetGeometryPlug):
                        blendShapeLib.regenerateBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)

                count += 1
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(count)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

            self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)

    @undoable
    def regenerateShapesCallback(self, treeWidget, progressBar=None):
        '''
        '''
        result = cmds.confirmDialog(title='Shapes regeneration', message='Be carefull, the shapes will be regenerated with the current assigned weight maps, after the reconnections, if the shapes seem to have a different strength,\nthis is due to the weights, set the weights to 1.0 to be sure the shape is ok\nWould you want to continue?', button=['Yes', 'No'], defaultButton='No', cancelButton='No', dismissString='No')
        if result == 'No':
            return
        blendShapeNode = treeWidget.topLevelItem(0).text(0)

        forceRegeneration = self.checkBoxForceGeneration.checkState()
        forceReconnection = self.checkBoxForceConnection.checkState()
        forceUnlock = self.checkBoxForceUnlock.checkState()

        blendShapeLib.regenerateBlendShapeTargets(blendShapeNode, forceRegeneration, forceReconnection, forceUnlock, progressBar=progressBar)
        self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)

    @undoable
    def extractShapeXYZCallback(self, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            for treeWidgetItem in treeWidgetItemList:
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                    infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                    if infos:
                        blendShapeNode = infos[0]
                        inputTargetShape = infos[1][0]
                        inputTargetIndex = infos[1][1]
                        dgLib.setDeformersChainEnvelop(inputTargetShape, .0)
                        inputTarget = dagLib.getFirstTransform(inputTargetShape)
                        target = dagLib.getFirstTransform(infos[2][2])

                        extractResult = blendShapeLib.extractShapeXYZ(inputTarget, target, self.progressBarBlendShapeOperations)
                        cmds.hide(extractResult)
                        if self.checkBoxAddToBlendShape.checkState() == Qt.Checked:
                            for newTarget in extractResult:
                                blendShapeLib.addBlendShapeTargets(blendShapeNode, inputTargetIndex, newTarget)

                        dgLib.setDeformersChainEnvelop(inputTargetShape, 1.0)

            self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)

    @undoable
    def duplicateShapeCallback(self, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            treeWidgetItem = treeWidgetItemList[-1]
            if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias' or self.treeWidgetItemSelectionType(treeWidgetItem) == 'inputTarget':
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    blendShapeNode = infos[0]
                    inputTargetShape = infos[1][0]
                    inputTarget = dagLib.getFirstTransform(inputTargetShape)
                    inputTargetIndex = infos[1][1]
                    targetShape = infos[2][2]

                    newTargetName = ''
                    if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                        if cmds.objExists(targetShape):
                            newTargetName = dagLib.getFirstTransform(targetShape)
                    elif self.treeWidgetItemSelectionType(treeWidgetItem) == 'inputTarget':
                        if cmds.objExists(inputTargetShape):
                            newTargetName = dagLib.getFirstTransform(inputTargetShape)

                    result = cmds.promptDialog(text=newTargetName, title='Duplicate Shape', message='Enter Name: ', button=('OK', 'Cancel'), defaultButton='OK', cancelButton='Cancel', dismissString='Cancel')
                    if result == 'OK':
                        excludeList = []
                        isDupBaseShape = self.checkBoxDuplicateBaseShape.isChecked()
                        if not isDupBaseShape:
                            excludeList = [blendShapeNode]

                        newTargetName = cmds.promptDialog(query=True, text=True)
                        dgLib.setDeformersChainEnvelop(inputTargetShape, .0, excludeList)
                        newTarget = cmds.duplicate(inputTarget, rr=True, name=newTargetName)[0]
                        dagLib.cleanShapeOrig(newTarget, fix=True)
                        cmds.hide(newTarget)

                        if self.checkBoxAddToBlendShape.checkState() == Qt.Checked:
                            index = blendShapeLib.addBlendShapeTargets(blendShapeNode, inputTargetIndex, newTarget)
                            blendShapeLib.setBlendShapeAliasAttrsWeight(blendShapeNode, .0)
                            weightAttr = 'weight[{0}]'.format(index)
                            aliasName = blendShapeLib.getAliasAttrFromWeightAttr(blendShapeNode, weightAttr)
                            cmds.setAttr('{0}.{1}'.format(blendShapeNode, aliasName), 1.0)
                            self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)
                            cmds.select(inputTarget)

                        dgLib.setDeformersChainEnvelop(inputTargetShape, 1.0)

                        self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)

    def selectNonZeroSlidersCallback(self, treeWidget):
        '''
        Select all the sliders in the source blendShape targets treeWidget that are set to a value different than 0%
        '''
        it = QTreeWidgetItemIterator(treeWidget)
        self.treeWidgetUnselectAllItems(treeWidget)
        while it.value():
            item = it.value()
            if len(item.text(6)) and item.text(6) != '0.0%':
                treeWidget.setItemSelected(item, True)

            it.next()

    def resetSlidersCallback(self):
        '''
        '''
        if self.sliders:
            for slider in self.sliders:
                slider.setSliderValue(.0)

    def setSlidersCallback(self):
        '''
        '''
        value = self.doubleSpinBoxValue.value()
        checkState = self.radioButtonAbsolute.isChecked()
        if self.sliders:
            for slider in self.sliders:
                if checkState is True:
                    slider.setSliderValue(value)
                else:
                    currentValue = slider.getSliderValue()
                    newValue = currentValue + value
                    if newValue >= slider.getMinValue() and newValue <= slider.getMaxValue():
                        slider.setSliderValue(newValue)

    @undoable
    def buildMirrorMapCallback(self, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            treeWidgetItem = treeWidgetItemList[-1]
            if self.treeWidgetItemSelectionType(treeWidgetItem) != 'blendShape':
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                inputTargetShape = infos[1][0]
                axe = self.comboBoxMirrorMapAxe.currentText()
                tolerance = self.doubleSpinBoxPositionTolerance.value()
                self.mirrorMap = meshLib.buildMirrorMap(inputTargetShape, axe, tolerance, verbose=False, progressBar=self.progressBarBlendShapeOperations)
            else:
                cmds.error('[buildMirrorMapCallback] Select an output geometry in order to build the mirror map')
        else:
            cmds.error('[buildMirrorMapCallback] Select an output geometry in order to build the mirror map')

    @undoable
    def createBlendShapeCallBack(self, lineEdit, treeWidget, refreshButton):
        '''
        '''
        blendShapeNode = ''
        meshes = cmds.filterExpand(ex=True, sm=12) or []
        if meshes:
            mesh = meshes[-1]
            meshShape = dagLib.getFirstShape(mesh)
            blendShapeName = ''
            result = cmds.promptDialog(title='New BlendShape Name', message='Enter Name: ', text='blendShape#', button=('OK', 'Cancel'), defaultButton='OK', cancelButton='Cancel', dismissString='Cancel')
            if result == 'OK':
                blendShapeName = cmds.promptDialog(query=True, text=True)
                cmd = 'cmds.blendShape("{0}", name="{1}"'.format(meshShape, blendShapeName)
                order = self.comboBoxDeformationOrder.currentText()
                if order == 'Before':
                    cmd += ', before=True'
                if order == 'After':
                    cmd += ', after=True'
                if order == 'Split':
                    cmd += ', split=True'
                if order == 'Front of chain':
                    cmd += ', frontOfChain=True'
                if order == 'Parallel':
                    cmd += ', parallel=True'
                if order == 'After reference':
                    cmd += ', afterReference=True'

                cmd += ')'

                res = Ressources(self.iconsPath)
                size = QSize(12, 12)
                try:
                    # print(cmd)
                    result = eval(cmd)
                    blendShapeNode = result[0]
                    lineEdit.setText(blendShapeNode)
                    self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)

                    refreshButton.setIcon(res.icon('refreshEnable'))
                    refreshButton.SetIconSize(size)
                    refreshButton.setEnabled(True)
                except:
                    refreshButton.setIcon(res.icon('refreshDisable'))
                    refreshButton.SetIconSize(size)
                    refreshButton.setEnabled(False)
                    raise
        else:
            cmds.error('[createBlendShapeCallBack] Select a polygonal mesh before creating a blendShape node')

    @undoable
    def deleteBlendShapeCallback(self, lineEdit, treeWidget, refreshButton):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            treeWidgetItem = treeWidgetItemList[-1]
            if self.treeWidgetItemSelectionType(treeWidgetItem) == 'blendShape':
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    blendShapeNode = infos[0]
                    isShapesDeleted = self.checkBoxDeleteShapes.isChecked()
                    if cmds.objExists(blendShapeNode):
                        targets = []
                        if isShapesDeleted:
                            targets = blendShapeLib.getBlendShapeInputTargetItems(blendShapeNode, returnTransform=True)
                            if targets:
                                cmds.delete(targets)

                        cmds.delete(blendShapeNode)

                    lineEdit.setText('')
                    treeWidget.clear()
                    res = Ressources(self.iconsPath)
                    size = QSize(12, 12)
                    refreshButton.setIcon(res.icon('refreshDisable'))
                    refreshButton.setIconSize(size)
                    refreshButton.setEnabled(False)

                    treeWidgetName = self.retreiveAttributeSID(treeWidget)
                    if treeWidgetName == 'treeWidgetSourceTargets':
                        otherBlendShape = self.lineEditBlendShapeDestination.text()
                        if otherBlendShape == blendShapeNode:
                            self.lineEditBlendShapeDestination.setText('')
                            self.treeWidgetDestinationTargets.clear()
                            self.pushButtonRefreshDestinationBlendShape.setIcon(res.icon('refreshDisable'))
                            self.pushButtonRefreshDestinationBlendShape.setIconSize(size)
                            self.pushButtonRefreshDestinationBlendShape.setEnabled(False)
                    elif treeWidgetName == 'treeWidgetDestinationTargets':
                        otherBlendShape = self.lineEditBlendShapeSource.text()
                        if otherBlendShape == blendShapeNode:
                            self.lineEditBlendShapeSource.setText('')
                            self.treeWidgetSourceTargets.clear()
                            self.pushButtonRefreshSourceBlendShape.setIcon(res.icon('refreshDisable'))
                            self.pushButtonRefreshSourceBlendShape.setIconSize(size)
                            self.pushButtonRefreshSourceBlendShape.setEnabled(False)
            else:
                cmds.error('[deleteBlendShapeCallback] Select the blendShape node in the tree list')
        else:
            cmds.error('[deleteBlendShapeCallback] Select the blendShape node in the tree list')

    @undoable
    def addGeometryToBlendShapeCallback(self, lineEdit, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            treeWidgetItem = treeWidgetItemList[-1]
            if self.treeWidgetItemSelectionType(treeWidgetItem) == 'blendShape':
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    blendShapeNode = infos[0]
                    if cmds.objExists(blendShapeNode):
                        meshes = cmds.filterExpand(ex=True, sm=12) or []
                        if meshes:
                            for mesh in meshes:
                                meshShape = dagLib.getFirstShape(mesh)
                                deformedGeometries = cmds.blendShape(blendShapeNode, query=True, geometry=True) or []
                                if meshShape not in deformedGeometries:
                                    cmds.blendShape(blendShapeNode, edit=True, geometry=meshShape)
                                else:
                                    cmds.warning('[addGeometryToBlendShapeCallback] Shape {0} is already deformed by blendShape {1}'.format(meshShape, blendShapeNode))
                            self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)
                        else:
                            cmds.error('[addGeometryToBlendShapeCallback] Select a polygon object')
            else:
                cmds.error('[addGeometryToBlendShapeCallback] Select the blendShape node in the tree list')
        else:
            cmds.error('[addGeometryToBlendShapeCallback] Select the blendShape node in the tree list')

    @undoable
    def removeGeometryFromBlendShapeCallback(self, lineEdit, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        for treeWidgetItem in treeWidgetItemList:
            if self.treeWidgetItemSelectionType(treeWidgetItem) == 'inputTarget':
                meshShape = treeWidgetItem.text(1)
                blendShapeNode = treeWidgetItem.parent().text(0)
                deformedGeometries = cmds.blendShape(blendShapeNode, query=True, geometry=True)
                if meshShape in deformedGeometries:
                    cmds.blendShape(blendShapeNode, edit=True, remove=True, geometry=meshShape)
                else:
                    cmds.warning('[removeGeometryFromBlendShapeCallback] Shape {0} is not deformed by blendShape {1}'.format(meshShape, blendShapeNode))
            # else:
                # cmds.warning('[removeGeometryFromBlendShapeCallback] Select an output geometry')
        self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)

    @undoable
    def addShapeCallback(self, treeWidget):
        '''
        '''
        meshes = cmds.filterExpand(ex=True, sm=12) or []
        if meshes:
            treeWidgetItemList = treeWidget.selectedItems()
            if len(treeWidgetItemList) == 1:
                treeWidgetItem = treeWidgetItemList[0]
                if self.treeWidgetItemSelectionType(treeWidgetItem) == "inbetween":
                    cmds.error('[addShapeCallback] Select only one mesh to add an inbetween, multi meshes for targets')
                for target in meshes:
                    targetShape = dagLib.getFirstShape(target)

                    topologyCheck = False
                    if self.checkBoxTopology.isChecked():
                        topologyCheck = True

                    if self.treeWidgetItemSelectionType(treeWidgetItem) == "blendShape":  # The target will be add to all the input
                        infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                        if infos:
                            blendShapeNode = infos[0]
                            geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
                            for inputTargetIndex in geometryIndices:
                                try:
                                    blendShapeLib.addBlendShapeTargets(blendShapeNode, inputTargetIndex, target, topologyCheck=topologyCheck)
                                except:
                                    continue
                    elif self.treeWidgetItemSelectionType(treeWidgetItem) == "inputTarget":  # The target will be add to the selected inputTarget
                        infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                        if infos:
                            blendShapeNode = infos[0]
                            inputTargetIndex = infos[1][1]
                            blendShapeLib.addBlendShapeTargets(blendShapeNode, inputTargetIndex, target, topologyCheck=topologyCheck)
                    elif self.treeWidgetItemSelectionType(treeWidgetItem) == "alias":  # The target will be add as inbetween to the selected target
                        infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                        if infos:
                            blendShapeNode = infos[0]
                            inputTargetIndex = infos[1][1]
                            inputTargetGroupIndex = infos[2][1]
                            # print('{0} -> {1} -> {2}'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex))
                            inbetweenWeight = self.doubleSpinBoxInbetweenWeight.value()
                            if self.checkBoxAddInBetween.isChecked():
                                inputTargetItemIndex = int(inbetweenWeight * 1000 + 5000)
                                if not blendShapeLib.isBlendShapeInputTargetItemConnected(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex):
                                    blendShapeLib.addBlendShapeTargets(blendShapeNode, inputTargetIndex, target, inputTargetGroupIndex, inbetween=True, inbetweenWeight=inbetweenWeight, topologyCheck=topologyCheck)
                                else:
                                    result = cmds.confirmDialog(title='Add inbetween Shape', message='There is already a inbetween target connected,\nswap the old inbetween target with the new one?', button=['Yes', 'No'], defaultButton='No', cancelButton='No', dismissString='No')
                                    if result == 'OK':
                                        inputTargetItemShape = blendShapeLib.getBlendShapeInputTargetItem(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
                                        cmds.warning('[addShapeCallback] Replacing target {0} with target {1}'.format(inputTargetItemShape, targetShape))
                                        blendShapeLib.replaceBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex, target, topologyCheck)
                            else:
                                weight = infos[2][3]
                                inputTargetItemIndex = int(weight * 1000 + 5000)
                                if not blendShapeLib.isBlendShapeInputTargetItemConnected(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex):
                                    blendShapeLib.addBlendShapeTargets(blendShapeNode, inputTargetIndex, target, inputTargetGroupIndex, inbetween=False, inbetweenWeight=weight, topologyCheck=topologyCheck)
                                else:
                                    result = cmds.confirmDialog(title='Add Shape', message='There is already a target connected,\nswap the old target with the new one?', button=['Yes', 'No'], defaultButton='No', cancelButton='No', dismissString='No')
                                    if result == 'OK':
                                        inputTargetItemShape = blendShapeLib.getBlendShapeInputTargetItem(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
                                        cmds.warning('[addShapeCallback] Replacing target {0} with target {1}'.format(inputTargetItemShape, targetShape))
                                        blendShapeLib.replaceBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex, target, topologyCheck)

                self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)
            else:
                cmds.error('[addShapeCallback] Select only on item in the tree')
        else:
            cmds.error('[addShapeCallback] Select meshes to add as targets or inbetween')

    @undoable
    def swapTargetCallback(self, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if len(treeWidgetItemList) == 1:
            treeWidgetItem = treeWidgetItemList[0]
            meshes = cmds.filterExpand(ex=True, sm=12) or []
            if meshes:
                target = meshes[0]
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    if (self.treeWidgetItemSelectionType(treeWidgetItem) == "alias" or self.treeWidgetItemSelectionType(treeWidgetItem) == "inbetween"):
                        blendShapeNode = infos[0]
                        inputTargetIndex = infos[1][1]
                        inputTargetGroupIndex = infos[2][1]
                        if self.treeWidgetItemSelectionType(treeWidgetItem) == "alias":
                            weight = infos[2][3]
                            inputTargetItemIndex = int(weight * 1000 + 5000)
                        elif self.treeWidgetItemSelectionType(treeWidgetItem) == "inbetween":
                            inputTargetGroupIndex = infos[2][1]
                            weight = infos[3][1]
                            inputTargetItemIndex = int(weight * 1000 + 5000)

                        checkBoxTopology = False
                        if self.checkBoxTopology.isChecked():
                            checkBoxTopology = True

                        blendShapeLib.replaceBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex, target, checkBoxTopology)

                        shape = blendShapeLib.getBlendShapeInputTargetItem(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
                        if self.treeWidgetItemSelectionType(treeWidgetItem) == "alias":
                            treeWidgetItem.setText(3, shape)
                        elif self.treeWidgetItemSelectionType(treeWidgetItem) == "inbetween":
                            treeWidgetItem.setText(4, shape)

                        # self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)
            else:
                cmds.error('[swapTargetCallback] select a mesh a target in the blendShape node treeWidget')
        elif len(treeWidgetItemList) == 2:
            sourceItem = treeWidgetItemList[0]
            destItem = treeWidgetItemList[1]
            if (self.treeWidgetItemSelectionType(sourceItem) == "alias" or self.treeWidgetItemSelectionType(sourceItem) == "inbetween") and (self.treeWidgetItemSelectionType(destItem) == "alias" or self.treeWidgetItemSelectionType(destItem) == "inbetween"):
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(sourceItem)
                blendShapeNode = infos[0]
                sourceInputTargetIndex = infos[1][1]
                sourceInputTargetGroupIndex = infos[2][1]
                if self.treeWidgetItemSelectionType(sourceItem) == "alias":
                    weight = infos[2][3]
                elif self.treeWidgetItemSelectionType(sourceItem) == "inbetween":
                    weight = infos[3][1]

                sourceInputTargetItemIndex = int(weight * 1000 + 5000)

                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(destItem)
                destInputTargetIndex = infos[1][1]
                destInputTargetGroupIndex = infos[2][1]
                if self.treeWidgetItemSelectionType(destItem) == "alias":
                    weight = infos[2][3]
                elif self.treeWidgetItemSelectionType(destItem) == "inbetween":
                    weight = infos[3][1]

                destInputTargetItemIndex = int(weight * 1000 + 5000)

                checkBoxTopology = False
                if self.checkBoxTopology.isChecked():
                    checkBoxTopology = True

                blendShapeLib.swapBlendShapeTargets(blendShapeNode, sourceInputTargetIndex, sourceInputTargetGroupIndex, sourceInputTargetItemIndex,
                                                    blendShapeNode, destInputTargetIndex, destInputTargetGroupIndex, destInputTargetItemIndex,
                                                    topologyCheck=checkBoxTopology)

                self.swapTreeWidgetItems(sourceItem, destItem)
                # self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)

    @undoable
    def removeShapeCallback(self, treeWidget):
        '''
        Remove a shape from the blendShape node, if there is some in-betweens, they will be removed too
        TODO: check the in-betweens under the main shape
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        blendShapeNode = ''
        for treeWidgetItem in treeWidgetItemList:
            if self.treeWidgetItemSelectionType(treeWidgetItem) == "alias" or self.treeWidgetItemSelectionType(treeWidgetItem) == "inbetween":
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    # parent = treeWidgetItem.parent()
                    # index = parent.indexOfChild(treeWidgetItem)

                    blendShapeNode = infos[0]
                    inputTargetIndex = infos[1][1]
                    inputTargetGroupIndex = infos[2][1]
                    if self.treeWidgetItemSelectionType(treeWidgetItem) == "alias":
                        weight = infos[2][3]

                    elif self.treeWidgetItemSelectionType(treeWidgetItem) == "inbetween":
                        weight = infos[3][1]

                    inputTargetItemIndex = int(weight * 1000 + 5000)

                    try:
                        if blendShapeLib.isBlendShapeInputTargetItemConnected(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex):
                            blendShapeLib.removeBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
                        else:
                            result = cmds.confirmDialog(title='Remove Shape', message="There isn't any target connected,\nRegenerate the target?", button=['Yes', 'No'], defaultButton='No', cancelButton='No', dismissString='No')
                            if result == 'OK':
                                blendShapeLib.regenerateBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
                                blendShapeLib.removeBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)

                        # parent.takeChild(index)

                    except:
                        raise
        if cmds.objExists(blendShapeNode):
            self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)

        # self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)

    @undoable
    def moveShapeCallback(self, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        treeWidgetItem = treeWidgetItemList[-1]
        if self.treeWidgetItemSelectionType(treeWidgetItem) == "alias" or self.treeWidgetItemSelectionType(treeWidgetItem) == "inbetween":
            infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
            if infos:
                blendShapeNode = infos[0]
                inputTargetIndex = infos[1][1]
                inputTargetGroupIndex = infos[2][1]
                if self.treeWidgetItemSelectionType(treeWidgetItem) == "alias":
                    weight = infos[2][3]
                elif self.treeWidgetItemSelectionType(treeWidgetItem) == "inbetween":
                    weight = infos[3][1]

                currentInputTargetItemIndex = int(weight * 1000 + 5000)
                newWeight = self.doubleSpinBoxNewWeight.value()
                newInputTargetItemIndex = int(newWeight * 1000 + 5000)
                blendShapeLib.moveBlendShapeTargetIndex(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, currentInputTargetItemIndex, newInputTargetItemIndex)
                treeWidgetItem.setText(5, str(newWeight))  # Update the weight at column 5 in the treeWidget
                # search for the item with the same weight that have been swap so we should swap the treeWidgetItems
                #
                if self.treeWidgetItemSelectionType(treeWidgetItem) == "inbetween":
                    aliasItem = treeWidgetItem.parent()
                    childCount = aliasItem.childCount()
                    if childCount > 0:
                        for i in range(childCount):
                            childItem = aliasItem.child(i)
                            if childItem is not treeWidgetItem:
                                w = float(childItem.text(5))
                                if w == newWeight:
                                    self.swapTreeWidgetItems(treeWidgetItem, childItem)
                                    childItem.setText(5, str(weight))
                                    childItem.setSelected(False)
                                    treeWidgetItem.setSelected(True)
                                    break

    @undoable
    def selectItemsCallback(self, treeWidget):
        '''
        Select the different items highlighted in the treeWidget
        '''
        selection = []
        treeWidgetItemList = treeWidget.selectedItems()
        for treeWidgetItem in treeWidgetItemList:
            infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
            if infos:
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'blendShape':
                    blendShapeNode = infos[0]
                    selection.append(blendShapeNode)
                elif self.treeWidgetItemSelectionType(treeWidgetItem) == 'inputTarget':
                    geometry = infos[1][0]
                    selection.append(geometry)
                elif self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                    target = infos[2][2]
                    selection.append(target)
                elif self.treeWidgetItemSelectionType(treeWidgetItem) == 'inbetween':
                    inbetween = infos[3][0]
                    selection.append(inbetween)

        if selection:
            # cmds.setToolTo('selectSuperContext')
            cmds.select(selection)

    def swapTreeWidgetItems(self, treeWidgetItemA, treeWidgetItemB):
        '''
        '''
        if treeWidgetItemA is not treeWidgetItemB:
            treeWidgetA = treeWidgetItemA.treeWidget()
            treeWidgetB = treeWidgetItemA.treeWidget()

            treeWidgetAExpanded = treeWidgetItemA.isExpanded()
            treeWidgetBExpanded = treeWidgetItemB.isExpanded()

            # get the indexes
            #
            parentA = treeWidgetItemA.parent()
            if parentA is None:
                indexA = treeWidgetA.indexOfTopLevelItem(treeWidgetItemA)
            else:
                indexA = parentA.indexOfChild(treeWidgetItemA)

            parentB = treeWidgetItemB.parent()
            if parentB is None:
                indexB = treeWidgetB.indexOfTopLevelItem(treeWidgetItemB)
            else:
                indexB = parentB.indexOfChild(treeWidgetItemB)

            # remove the the widgets matching the indexes
            #
            if indexA > indexB:
                if parentA is None:
                    removedTreeWidgetA = treeWidgetA.takeTopLevelItem(indexA)
                else:
                    removedTreeWidgetA = parentA.takeChild(indexA)

                if parentB is None:
                    removedTreeWidgetB = treeWidgetB.takeTopLevelItem(indexB)
                else:
                    removedTreeWidgetB = parentB.takeChild(indexB)

                # add the removed widget
                #
                if parentB is None:
                    treeWidgetB.insertTopLevelItem(removedTreeWidgetA, indexB)
                else:
                    parentB.insertChild(indexB, removedTreeWidgetA)

                if parentA is None:
                    treeWidgetA.insertTopLevelItem(removedTreeWidgetB, indexA)
                else:
                    parentA.insertChild(indexA, removedTreeWidgetB)
            else:
                if parentB is None:
                    removedTreeWidgetB = treeWidgetB.takeTopLevelItem(indexB)
                else:
                    removedTreeWidgetB = parentB.takeChild(indexB)

                if parentA is None:
                    removedTreeWidgetA = treeWidgetA.takeTopLevelItem(indexA)
                else:
                    removedTreeWidgetA = parentA.takeChild(indexA)

                # add the removed widget
                #
                if parentA is None:
                    treeWidgetA.insertTopLevelItem(removedTreeWidgetB, indexA)
                else:
                    parentA.insertChild(indexA, removedTreeWidgetB)

                if parentB is None:
                    treeWidgetB.insertTopLevelItem(removedTreeWidgetA, indexB)
                else:
                    parentB.insertChild(indexB, removedTreeWidgetA)

            removedTreeWidgetA.setSelected(True)
            removedTreeWidgetB.setSelected(True)

            removedTreeWidgetA.setExpanded(treeWidgetAExpanded)
            removedTreeWidgetB.setExpanded(treeWidgetBExpanded)

    @undoable
    def mirrorShapeCallback(self, treeWidget, isFlip=False):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            for treeWidgetItem in treeWidgetItemList:
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                    infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                    if infos:
                        blendShapeNode = infos[0]
                        inputTargetIndex = infos[1][1]
                        shape = infos[2][2]
                        newName = ''
                        if cmds.objExists(shape):
                            newName = dagLib.getFirstTransform(shape)

                        createNewObject = self.checkBoxMirrorFlipAsNewShape.isChecked()
                        if createNewObject:
                            result = cmds.promptDialog(title='Mirror/Flip Shape', message='Enter Name: ', button=('OK', 'Cancel'), defaultButton='OK', cancelButton='Cancel', dismissString='Cancel', text=newName)
                            if result == 'OK':
                                newName = cmds.promptDialog(query=True, text=True)
                            else:
                                return
                        newObject = blendShapeLib.mirrorShape(shape, self.mirrorMap, self.comboBoxMirrorMapAxe.currentText(), createNewObject, newName, flip=isFlip, progressBar=self.progressBarBlendShapeOperations)
                        if self.checkBoxMirrorFlipAsNewShape.isChecked():
                            topologyCheck = self.checkBoxTopology.isChecked()
                            blendShapeLib.addBlendShapeTargets(blendShapeNode, inputTargetIndex, newObject, topologyCheck=topologyCheck)
                            self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)

    @undoable
    def pruneBlendShapeCallback(self, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            treeWidgetItem = treeWidgetItemList[0]
            if self.treeWidgetItemSelectionType(treeWidgetItem) == 'blendShape':
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    blendShapeNode = infos[0]
                    result = cmds.confirmDialog(title='BlendShape Pruning', message='Be carefull, non deformed points in the actual configuration will be removed,\neven for the in-between(s).\nAre you sure?', button=['Yes', 'No'], defaultButton='No', cancelButton='No', dismissString='No')
                    if result == 'Yes':
                        cmds.blendShape(blendShapeNode, edit=True, prune=True)

    @undoable
    def bakeTopologyCallback(self, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            treeWidgetItem = treeWidgetItemList[0]
            if self.treeWidgetItemSelectionType(treeWidgetItem) == 'inputTarget':
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    blendShapeNode = infos[0]  # @UnusedVariable
                    inputTarget = infos[1][0]
                    result = cmds.confirmDialog(title='Topology baking', message='All modeling operations in the history whether they are before or after the deformers in the history of {0} will be baked.\nAre you sure?'.format(inputTarget), button=['Yes', 'No'], defaultButton='No', cancelButton='No', dismissString='No')
                    if result == 'Yes':
                        blendShapeLib.bakeTopology(inputTarget)

    @undoable
    def selectMovedCallback(self, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            if self.isTreeWidgetSelectionType(treeWidget, 'alias'):
                blendShapeNode = ''
                outputGeometry = ''
                outputGeometryIndex = -1
                selectedAliases = []
                selectedActivationWeights = []
                for treeWidgetItem in treeWidgetItemList:
                    infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                    if not cmds.objExists(blendShapeNode):
                        blendShapeNode = infos[0]

                    if not cmds.objExists(outputGeometry):
                        outputGeometry = infos[1][0]
                        outputGeometryIndex = infos[1][1]

                    selectedAliases.append(infos[2][0])  # store the alias name and its 100% activation weight
                    selectedActivationWeights.append(infos[2][3])

                if outputGeometryIndex == -1:
                    raise RuntimeError('[selectMovedCallback] Unable to find the input geometry index')
                # save the aliases values, and set the selected ones to their activation values
                #
                aliases = blendShapeLib.getBlendShapeAliasAttrs(blendShapeNode)  # retreive all the aliases
                values = []
                for alias in aliases:
                    values.append(cmds.getAttr('{0}.{1}'.format(blendShapeNode, alias)))
                    if alias not in selectedAliases:
                        try:
                            cmds.setAttr('{0}.{1}'.format(blendShapeNode, alias), .0)
                        except:
                            pass
                    else:
                        try:
                            idx = selectedAliases.index(alias)
                            activationWeight = selectedActivationWeights[idx]
                            cmds.setAttr('{0}.{1}'.format(blendShapeNode, alias), activationWeight)
                        except:
                            pass

                inputPlug = '{0}.input[{1}].inputGeometry'.format(blendShapeNode, outputGeometryIndex)
                baseGeometry = dgLib.getFirstTypedConnected('shape', inputPlug, returnPlug=False, source=True, destination=False, depth=-1, verbose=False)
                controlPointSelection = []
                if cmds.objExists(baseGeometry):
                    intermediateObject = False
                    if dagLib.isIntermediate(baseGeometry):
                        intermediateObject = True
                        dagLib.setIntermediate(baseGeometry, False)
                    tolerance = self.doubleSpinBoxMovedTolerance.value()
                    controlPointsIndexes = blendShapeLib.getMovedPoints(baseGeometry, outputGeometry, tolerance)
                    if controlPointsIndexes:
                        controlPointSelection = blendShapeLib.buildControlPointSelection(outputGeometry, controlPointsIndexes)

                    if intermediateObject:
                        dagLib.setIntermediate(baseGeometry, intermediateObject)

                for i, alias in enumerate(aliases):
                    try:
                        cmds.setAttr('{0}.{1}'.format(blendShapeNode, alias), values[i])
                    except:
                        pass

                if controlPointSelection:
                    cmds.select(controlPointSelection)

    def copySelectionCallback(self):
        '''
        Copy the current selection (idx) on the class clipboard
        '''
        vertices = cmds.filterExpand(ex=True, sm=31) or []
        if vertices:
            del self.clipboard[:]
            for vertice in vertices:
                index = attributeLib.attributeIndexFromPlug(vertice, 'vtx')
                self.clipboard.append(index)

    @undoable
    def pasteSelectionCallback(self):
        '''
        Paste the current clipboard vtx indexes on the current object
        '''
        meshes = cmds.filterExpand(ex=True, sm=12) or []
        if meshes and len(self.clipboard):
            mesh = dagLib.getFirstShape(meshes[-1])
            if cmds.selectMode(query=True, object=True):
                cmds.selectType(objectComponent=True, allComponents=False)
                cmds.selectType(objectComponent=True, vertex=True)
            else:
                cmds.selectType(allComponents=False)
                cmds.selectType(vertex=True)

            cmds.hilite(mesh)
            selection = []

            different = meshLib.polyCompare(self.clipboardSource, faceDesc=True)
            if not different:  # Same topology
                for idx in self.clipboard:
                    item = '{0}.vtx[{1}]'.format(mesh, idx)
                    selection.append(item)

                cmds.select(selection)
            else:
                if not self.indexMatchingMap:
                    result = cmds.confirmDialog(button=['Cancel'], cancelButton='Cancel', defaultButton='cancel', dismissString='Cancel', icon='warning', message='The source and destination meshes are different\nno index matching map found.', title='Paste Selection warning')

    def buildIndexMatchingMap(self):
        """
        Build a map to match vertices in two differents meshes
        """
        self.indexMatchingMap.clear()



    def paintBlendShapeWeightsToolCheckedCallback(self, treeWidget, state):
        if self.pushButtonPaintBlendShapeWeightsTool.isChecked():
            treeWidgetItemList = treeWidget.selectedItems()
            if treeWidgetItemList:
                treeWidgetItem = treeWidgetItemList[0]
                treeWidget.setSelectionMode(QAbstractItemView.SingleSelection)
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                        infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                        if infos:
                            blendShapeNode = infos[0]
                            inputTarget = infos[1][0]
                            # inputTargetIndex = infos[1][1]
                            aliasName = infos[2][0]
                            # inputTargetGroupIndex = infos[2][1]
                            if cmds.objExists(blendShapeNode) and cmds.objExists(inputTarget):
                                # activate the slider at its max weight
                                #
                                slider = self.sliders[0].horizontalSliderBsItem  # there is only one slider selected if we go in this callback
                                slider.setValue(slider.maximum())

                                self.vtxSelection = cmds.filterExpand(ex=True, sm=31) or []
                                if self.vtxSelection:
                                    node = attributeLib.nodeFromPlug(self.vtxSelection[0])
                                    if dagLib.getFirstShape(node) != inputTarget:
                                        cmds.select(inputTarget)

                                self.pushButtonPaintBlendShapeWeightsTool.setStyleSheet("background-color: rgb(200, 50, 50)")
                                self.widgetPaintTools.setFixedHeight(420)
                                # check the current selection for vertices
                                #
                                self.paintBlendShapeWeightsTool = PaintBlendShapeWeightsTool(blendShapeNode, aliasName, self.pushButtonPaintBlendShapeWeightsTool, self.widgetPaintTools, self.verticalLayoutPaintTools)
                            else:
                                self.pushButtonPaintBlendShapeWeightsTool.setChecked(False)
                        else:
                            self.pushButtonPaintBlendShapeWeightsTool.setChecked(False)
                else:
                    self.pushButtonPaintBlendShapeWeightsTool.setChecked(False)
            else:
                self.pushButtonPaintBlendShapeWeightsTool.setChecked(False)
        else:
            self.clearLayout(self.verticalLayoutPaintTools)
            self.paintBlendShapeWeightsTool.close()
            del self.paintBlendShapeWeightsTool
            self.paintBlendShapeWeightsTool = None

            if self.vtxSelection:
                cmds.hilite(attributeLib.nodeFromPlug(self.vtxSelection[0]))
                cmds.select(self.vtxSelection)

            self.widgetPaintTools.setFixedHeight(0)
            self.pushButtonPaintBlendShapeWeightsTool.setStyleSheet("")
            self.treeWidgetSourceTargets.setSelectionMode(self.treeWidgetSourceTargetsSelectionMode)
            treeWidgetItemList = treeWidget.selectedItems()
            if treeWidgetItemList:
                treeWidgetItem = treeWidgetItemList[0]
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                    infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                    if infos:
                        blendShapeNode = infos[0]
                        self.refreshBlendShapeTreeListCallback(blendShapeNode, treeWidget)
                        # activate the slider at its max weight
                        #
                        # slider = self.sliders[0].horizontalSliderBsItem  # there is only one slider selected if we go in this callback
                        # slider.setValue(.0)

    @undoable
    def selectTargetWeightedVerticesCallback(self, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            treeWidgetItem = treeWidgetItemList[0]
            if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    blendShapeNode = infos[0]
                    inputTargetIndex = infos[1][1]
                    inputTargetGroupIndex = infos[2][1]
                    if cmds.objExists(blendShapeNode):
                        blendShapeLib.selectBlendShapeTargetWeightedVertices(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, threshold=self.doubleSpinBoxSelectionThreshold.value(), reverse=self.checkBoxSelectionInverse.isChecked())

    @undoable
    def copyTargetWeightsCallback(self, treeWidgetSource, treeWidgetDestination):
        '''
        '''
        treeWidgetItemListSource = treeWidgetSource.selectedItems()
        if treeWidgetItemListSource:
            treeWidgetItemSource = treeWidgetItemListSource[0]
            treeWidgetItemListDestination = treeWidgetDestination.selectedItems()
            if treeWidgetItemListDestination:
                treeWidgetItemDestination = treeWidgetItemListDestination[0]
                if self.treeWidgetItemSelectionType(treeWidgetItemSource) == 'alias' and self.treeWidgetItemSelectionType(treeWidgetItemSource) == 'alias':
                    infosSource = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItemSource)
                    infosDest = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItemDestination)
                    if infosSource and infosDest:
                        blendShapeNodeSource = infosSource[0]
                        inputTargetIndexSource = infosSource[1][1]
                        inputTargetGroupIndexSource = infosSource[2][1]
                        blendShapeNodeDestination = infosDest[0]
                        inputTargetIndexDestination = infosDest[1][1]
                        inputTargetGroupIndexDestination = infosDest[2][1]
                        if cmds.objExists(blendShapeNodeSource) and cmds.objExists(blendShapeNodeSource):
                            blendShapeLib.copyBlendShapeTargetWeights(blendShapeNodeSource, inputTargetIndexSource, inputTargetGroupIndexSource, blendShapeNodeDestination, inputTargetIndexDestination, inputTargetGroupIndexDestination, progressBar=self.progressBarBlendShapeOperations)

    @undoable
    def reverseTargetWeightsCallback(self, treeWidget):
        '''
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        treeWidgetItem = treeWidgetItemList[0]
        if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
            infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
            if infos:
                blendShapeNode = infos[0]
                inputTargetIndex = infos[1][1]
                inputTargetGroupIndex = infos[2][1]
                blendShapeLib.reverseBlendShapeTargetWeights(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, self.checkBoxReRange.isChecked(), progressBar=self.progressBarBlendShapeOperations)
                if self.paintBlendShapeWeightsTool is not None:
                    mel.eval('artBlendShapeSelectTarget("artAttrCtx", "' + infos[2][0] + '");')

    @undoable
    def mirrorTargetWeighsCallback(self, treeWidget, isFlip=False):
        '''
        Callback of the mirrorTargetWeights command
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        treeWidgetItem = treeWidgetItemList[0]
        if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
            infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
            if infos:
                blendShapeNode = infos[0]
                inputTargetIndex = infos[1][1]
                inputTargetGroupIndex = infos[2][1]
                blendShapeLib.mirrorBlendShapeTargetWeights(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, axe=self.comboBoxMirrorMapAxe.currentText(), flip=isFlip, tolerance=self.doubleSpinBoxPositionTolerance.value(), mirrorMap=self.mirrorMap, progressBar=self.progressBarBlendShapeOperations)
                if self.paintBlendShapeWeightsTool is not None:
                    mel.eval('artBlendShapeSelectTarget("artAttrCtx", "' + infos[2][0] + '");')

    @undoable
    def setTargetWeightCallback(self, treeWidget, progressBar=None):
        '''
        callback to set all the weight of the selected targets
        '''
        treeWidgetItemList = treeWidget.selectedItems()
        if treeWidgetItemList:
            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(treeWidgetItemList))
                progressBar.setVisible(True)
            count = 0
            for treeWidgetItem in treeWidgetItemList:
                if self.treeWidgetItemSelectionType(treeWidgetItem) == 'alias':
                    infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                    if infos:
                        blendShapeNode = infos[0]
                        inputTarget = infos[1][0]
                        inputTargetIndex = infos[1][1]
                        # target = infos[2][0]
                        inputTargetGroupIndex = infos[2][1]

                        value = self.doubleSpinBoxWeightValue.value()

                        weights = []
                        controlPoints = cmds.ls('{0}.controlPoints[*]'.format(inputTarget), fl=True)
                        cpCount = len(controlPoints)
                        weights = [value] * cpCount
                        blendShapeLib.setBlendShapeTargetWeights(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, weights, progressBar=progressBar)
                        if self.paintBlendShapeWeightsTool is not None:
                            mel.eval('artBlendShapeSelectTarget("artAttrCtx", "' + inputTarget + '");')

                count += 1
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(count)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

    @undoable
    def normalizeTargetsWeightsCallback(self, sourceTreeWidget, destTreeWidget, progressBar=None):
        '''
        callback to normalize multi weight maps assigned to different targets
        '''
        if self.isTreeWidgetSelectionType(sourceTreeWidget, 'alias') and self.isTreeWidgetSelectionType(destTreeWidget, 'alias'):
            blendShapeNodes = []
            inputTargetIndexes = []
            inputTargetGroupIndexes = []
            sourceTreeWidgetItemList, destTreeWidgetItemList = [], []
            if isinstance(sourceTreeWidget, QTreeWidget):
                sourceTreeWidgetItemList = sourceTreeWidget.selectedItems()
            if isinstance(destTreeWidget, QTreeWidget):
                destTreeWidgetItemList = destTreeWidget.selectedItems()
            treeWidgetItemList = sourceTreeWidgetItemList + destTreeWidgetItemList
            for treeWidgetItem in treeWidgetItemList:
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    blendShapeNodes.append(infos[0])
                    inputTargetIndexes.append(infos[1][1])
                    inputTargetGroupIndexes.append(infos[2][1])

            blendShapeLib.normalizeBlendShapesTargetWeights(blendShapeNodes, inputTargetIndexes, inputTargetGroupIndexes, norm=self.doubleSpinBoxNorm.value(), normBelow=self.checkBoxNormBelow.isChecked(), normAbove=self.checkBoxNormAbove.isChecked(), progressBar=progressBar)

    @undoable
    def pruneTargetsWeightsCallback(self, treeWidget, progressBar=None):
        '''
        Callback to prune the weights values under prune threshold
        '''
        if self.isTreeWidgetSelectionType(treeWidget, 'alias'):
            treeWidgetItemList = treeWidget.selectedItems()
            for treeWidgetItem in treeWidgetItemList:
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    blendShapeNode = infos[0]
                    inputTargetIndex = infos[1][1]
                    target = infos[2][0]
                    inputTargetGroupIndex = infos[2][1]
                    blendShapeLib.pruneBlendShapeTargetWeights(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, pruneBelow=self.doubleSpinBoxPruneThreshold.value(), progressBar=progressBar)
                    if self.paintBlendShapeWeightsTool is not None:
                        mel.eval('artBlendShapeSelectTarget("artAttrCtx", "' + target + '");')

    def tabWidgetMembersCurrentChangedCallback(self, index):
        """Callback to refresh the right treeWidget when the tab index is changed
        :param Int index: the current tab index
        """
        if index == 0:
            self.treeWidgetTemplates.refreshTemplatesCallback()
        elif index == 1:
            self.treeWidgetControls.refreshControlsCallback()

    def closeOpenTabCallback(self, senderWidget, index):
        """Callback to capture the closure of a tab event
        :param: int index: the index of the tab that receive the event
        """
        widget = self.tabWidget.widget(index)
        tabText = self.tabWidget.tabText(index)
        if isinstance(senderWidget, QTabWidget):
            self.tabWidget.removeTab(index)
            self.removedTabs[tabText] = widget
            # retreive the QAction in self.menuModes that match this tab name
            #
            actions = self.menuModes.findChildren(QAction)
            for a in actions[1:]:
                if a.text() == tabText:
                    a.setChecked(False)
                    self.saveActionCheckState(a)
        elif isinstance(senderWidget, QAction):
            if senderWidget.isChecked():
                tabText = senderWidget.text()
                if tabText in self.removedTabs:
                    widget = self.removedTabs[tabText]
                    currentIndex = self.tabWidget.indexOf(widget)
                    self.tabWidget.setCurrentIndex(currentIndex)
                    self.tabWidget.addTab(widget, tabText)
                    del self.removedTabs[tabText]  # remove the key from the dict
            else:
                self.tabWidget.removeTab(index)
                self.removedTabs[tabText] = widget

        # print self.removedTabs

    @undoable
    def copyComponentWeightCallback(self, treeWidget, progressBar=None):
        """
        Copy the selected weights of the current target to the clipboard
        """
        if self.isTreeWidgetSelectionType(treeWidget, 'alias'):
            componentList = cmds.filterExpand(ex=True, sm=[28, 31, 46]) or []
            if componentList:
                treeWidgetItemList = treeWidget.selectedItems()
                treeWidgetItem = treeWidgetItemList[0]
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    blendShapeNode = infos[0]
                    inputTargetShape = infos[1][0]
                    inputTargetGroupIndex = infos[2][1]
                    blendShapeLib.copyComponentWeight(inputTargetShape, blendShapeNode, componentList, sourceTargetIndex=inputTargetGroupIndex, progressBar=progressBar)

    @undoable
    def pasteComponentWeightCallback(self, treeWidget, progressBar=None):
        """
        Paste the weights clipboard to the selected component
        """
        if self.isTreeWidgetSelectionType(treeWidget, 'alias'):
            componentList = cmds.filterExpand(ex=True, sm=[28, 31, 46]) or []
            if componentList:
                treeWidgetItemList = treeWidget.selectedItems()
                treeWidgetItem = treeWidgetItemList[0]
                infos = self.getBlendShapeTreeWidgetItemSelectionInfos(treeWidgetItem)
                if infos:
                    blendShapeNode = infos[0]
                    inputTargetShape = infos[1][0]
                    inputTargetGroupIndex = infos[2][1]
                    blendShapeLib.pasteComponentWeight(inputTargetShape, blendShapeNode, componentList, sourceTargetIndex=inputTargetGroupIndex, progressBar=progressBar)

    @undoable
    def createBlendShapeLinkerCallback(self):
        """
        Callback to create the blendShape linker node
        """
        objectsWithBlendShape = self.getItemsFromListWidget(self.listWidgetBlendShapes)
        linkerName = self.lineEditLinkerName.text()
        shapeTools.createBlendShapeLinker(objectsWithBlendShape, linkerName=linkerName, multiplier=10.0, verbose=False)

    @undoable
    def connectFaceCallback(self, lineEditChannelsNode, lineEditFacialDescriptionFile, lineEditNamespaceFacePanel):
        """
        Callback called to connect the chan_face to the shp_link, to the shp_pose and to the faceUI
        :param lineEditChannelsNode: The QLineEdit where the name of the chan_face is stored
        :param lineEditFacialDescriptionFile: The QLineEdit where the description file is indicated
        """
        if isinstance(lineEditChannelsNode, QLineEdit) and isinstance(lineEditFacialDescriptionFile, QLineEdit) and isinstance(lineEditNamespaceFacePanel, QLineEdit):
            chan_face = lineEditChannelsNode.text()
            facialDescriptionFile = lineEditFacialDescriptionFile.text()
            namespace = lineEditNamespaceFacePanel.text()
            facialTools.connectFace(chan_face, facialDescriptionFile, namespace, verbose=False)

    @undoable
    def disconnectFaceCallback(self, lineEditChannelsNode):
        if isinstance(lineEditChannelsNode, QLineEdit):
            chan_face = lineEditChannelsNode.text()
            facialTools.disconnectFace(chan_face, deleteAttrs=True, verbose=False)

    @undoable
    def connectLookAtCallback(self):
        """
        Called to connect the Face panel control to the lookAt of the eyeBalls
        """
        lookControl = self.lineEditLookNode.text()
        eyeControlBaseName = self.lineEditEyeControlBaseName.text()
        cross = self.checkBoxCrossAttr.isChecked()
        crazy = self.checkBoxCrazyAttr.isChecked()
        facialTools.connectEyeLookAt(lookControl, eyeControlBaseName, divisions=('_R', '_L'), cross=cross, crazy=crazy)

    @undoable
    def connectIrisPupilleCallback(self):
        """
        Called to connect the pose group to the eye toon current pupille and iris size
        """
        poseNode = self.lineEditPoseNode.text()
        eyeToon = self.lineEditEyeToonBaseName.text()
        locations = self.lineEditEyeToonLocations.text().split(';')
        if locations:
            locations.insert(0, '')
            facialTools.connectIrisPupille_v002(poseNode, eyeToon, tuple(locations), divisions=('_R', '_L'))
        else:
            facialTools.connectIrisPupille(poseNode, eyeToon, divisions=('_R', '_L'))

    def compensateEyelidsScaleCallback(self):
        """
        Called to compensate the scale of the eye lids when the rolls attrs are used and we are at the limit of the clusters rotation (180°)
        """
        driver = self.lineEditEyeLidBaseName.text()
        facialTools.compensateEyelidsScale(driver=driver, divisions=('_R', '_L'))

    def connectSpecularCallback(self):
        '''
        Callback to constraint the specular mesh on the border of the iris
        '''
        divisions = ('_R', '_L')
        eyeGroupBaseName = self.lineEditEyeBallGroupBaseName.text()
        geoEyeBallBaseName = self.lineEditEyeBallMeshBaseName.text()
        specularMeshBaseName = self.lineEditSpecularMeshBaseName.text()
        specularControlBaseName = self.lineEditSpecularControlBaseName.text()
        for div in divisions:
            eyeGroup = eyeGroupBaseName + div
            geoEyeBall = geoEyeBallBaseName + div
            specularMesh = specularMeshBaseName + div
            specularControl = specularControlBaseName + div

            facialTools.connectSpecular(eyeGroup, geoEyeBall, specularControl, specularMesh, edgeBorder=292)  # edgeBorder is fixed for the current procedural eye


class BsSliderItem(QFrame, Ui_frameBsItem, QtUtils):
    '''
    Class that represent the dynamic slider connected to the blendShape
    '''
    def __init__(self, blendShape, sliderName, inputTargetIndex, parent, parentLayout, func=None):
        QFrame.__init__(self, parent)
        self.setupUi(self)
        parentLayout.addWidget(self)

        # UI update
        #
        self.iconsPath = path.join(path.dirname(__file__), "icons")
        self.ressource = Ressources(self.iconsPath)
        self.pushButtonPin.setIcon(self.ressource.icon('unpinned'))
        self.pushButtonPin.toggled.connect(self.sliderPinned)

        self.pushButtonReset.setIcon(self.ressource.icon('refresh'))
        self.pushButtonReset.clicked.connect(partial(self.setSliderValue, .0))

        self.pinned = False

        self.blendShapeNode = blendShape
        self.sliderName = sliderName
        self.inputTargetIndex = inputTargetIndex
        self.func = func
        self.plug = blendShape + '.' + sliderName

        self.oppositeSliderName = None
        self.oppositePlug = None

        # self.labelBsItem.setText(self.plug)
        self.labelBlendShapeNode.setText(self.blendShapeNode)
        self.lineEditBsItem.setText(self.sliderName)
        # self.labelBsItem.setMinimumWidth(200)
        # self.labelBsItem.setAlignment(Qt.AlignRight)
        # Looking for the min and max of the slider
        #
        self.inputTargetGroupIndex = blendShapeLib.getBlendShapeAliasAttrIndex(self.blendShapeNode, self.sliderName)
        inputTargetItemPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem'.format(self.blendShapeNode, self.inputTargetIndex, self.inputTargetGroupIndex)

        inputTargetItemIndexes = cmds.getAttr(inputTargetItemPlug, multiIndices=True)
        inputTargetItemIndexes.sort()
        self.minimum = 0.0
        self.maximum = 100.0
        if len(inputTargetItemIndexes) > 1:
            if inputTargetItemIndexes[0] < 5000:
                self.minimum = ((inputTargetItemIndexes[0] - 5000) / 1000) * 100.0
            if inputTargetItemIndexes[-1] > 6000:
                self.maximum = ((inputTargetItemIndexes[-1] - 5000) / 1000) * 100.0

        self.doubleSpinBoxMin.setValue(self.minimum)
        self.doubleSpinBoxMax.setValue(self.maximum)

        self.setMinValueCallback(self.minimum)
        self.setMaxValueCallback(self.maximum)

        self.currentValue = cmds.getAttr(self.plug) * 100.0
        value = mathLib.ceilTo(self.currentValue, 2)
        if self.currentValue > self.getMaxValue():
            self.setMaxValueCallback(value)
            self.doubleSpinBoxMax.setValue(value)
        if self.currentValue < self.getMinValue():
            self.setMinValueCallback(value)
            self.doubleSpinBoxMin.setValue(value)

        self.horizontalSliderBsItem.setValue(self.currentValue)
        self.doubleSpinBoxBsItem.setValue(self.currentValue)

        # Callbacks
        #
        self.horizontalSliderBsItem.valueChanged.connect(self.sliderValueChangedCallback)
        self.doubleSpinBoxBsItem.valueChanged.connect(self.doubleSpinBoxValueChangedCallback)

        self.doubleSpinBoxMin.valueChanged.connect(self.setMinValueCallback)
        self.doubleSpinBoxMax.valueChanged.connect(self.setMaxValueCallback)

        self.horizontalSliderBsItem.sliderPressed.connect(self.openUndoChunk)
        self.horizontalSliderBsItem.sliderReleased.connect(self.closeUndoChunk)

        # Add contextMenu to treeWidgetSourceTargets
        #
        self.lineEditBsItem.setContextMenuPolicy(Qt.CustomContextMenu)
        self.lineEditBsItem.customContextMenuRequested.connect(partial(self.menuContextLineEditBsItem, self.lineEditBsItem, self.lineEditBsOppositeItem))

        self.lineEditBsOppositeItem.setContextMenuPolicy(Qt.CustomContextMenu)
        self.lineEditBsOppositeItem.customContextMenuRequested.connect(partial(self.menuContextLineEditBsItem, self.lineEditBsOppositeItem, self.lineEditBsItem))

    def menuContextLineEditBsItem(self, lineEdit, otherLineEdit, point):
        '''
        Called when the user need to add an opposite target from the current blendShape registerd in the slider object
        '''
        if isinstance(lineEdit, QLineEdit) and isinstance(otherLineEdit, QLineEdit):
            if cmds.objExists(self.blendShapeNode):
                aliases = blendShapeLib.getBlendShapeAliasAttrs(self.blendShapeNode)
                if aliases:
                    currentOpposite = otherLineEdit.text()
                    menu = QMenu(self)
                    if lineEdit is self.lineEditBsOppositeItem:
                        action = menu.addAction('None')
                        action.triggered.connect(partial(self.updateBsItem, action, lineEdit))
                        menu.addSeparator()
                    for alias in aliases:
                        action = menu.addAction(alias)
                        if alias == currentOpposite:
                            action.setEnabled(False)
                            continue
                        action.triggered.connect(partial(self.updateBsItem, action, lineEdit))

                menu.exec_(QCursor.pos())

    def updateBsItem(self, action, lineEdit):
        """
        Call when the target item is released in the contextual menu
        :param lineEdit: The lineedit to update
        """
        if isinstance(action, QAction) and isinstance(lineEdit, QLineEdit):
            targetName = action.text()
            self.updateSlider(targetName, lineEdit)

    def updateSlider(self, targetName, lineEdit):
        """
        Set the opposite target
        :param lineEdit: The lineedit to update
        """
        if isinstance(lineEdit, QLineEdit):
            lineEdit.setText(targetName)
            if targetName == 'None':
                self.doubleSpinBoxMin.setValue(.0)
                self.oppositeSliderName = None
                self.oppositePlug = None
            else:
                if lineEdit is self.lineEditBsItem:
                    self.doubleSpinBoxMin.setValue(.0)
                    self.sliderName = targetName
                    self.plug = self.blendShapeNode + '.' + targetName
                elif lineEdit is self.lineEditBsOppositeItem:
                    self.doubleSpinBoxMin.setValue(self.doubleSpinBoxMax.value() * -1.0)
                    self.oppositeSliderName = targetName
                    self.oppositePlug = self.blendShapeNode + '.' + targetName

    def sliderPinned(self, state):
        """
        Called each time the pushButtonPin is toggled
        :param state: True or false
        """
        if state:
            self.pushButtonPin.setIcon(self.ressource.icon('pinned'))
            self.pinned = True
        else:
            self.pushButtonPin.setIcon(self.ressource.icon('unpinned'))
            self.pinned = False

    def isPinned(self):
        """
        Return True if the slider is pinned
        """
        return self.pinned

    def setPinned(self, state):
        """
        Pin/unpin the slider
        :param state: checked state of the slider
        """
        self.pushButtonPin.setChecked(state)

    def openUndoChunk(self):
        '''
        Open an undo chunk to avoid multi undo during the slide of the slider
        '''
        cmds.undoInfo(openChunk=True, chunkName=(self.sliderName + 'Slide'))

    def closeUndoChunk(self):
        '''
        Close an undo chunk immediatlyafter a sliding
        '''
        cmds.undoInfo(closeChunk=True)

    @undoable
    def sliderValueChangedCallback(self, value):
        '''
        '''
        plug = ''
        try:
            plug = self.plug
            cmds.setAttr(plug, (max(.0, value) / 100.0))
            if self.oppositePlug:
                plug = self.oppositePlug
                cmds.setAttr(plug, (abs(min(.0, value) / 100.0)))
            self.doubleSpinBoxBsItem.setValue(value)
        except:
            oldValue = cmds.getAttr(plug)
            oldValue *= 100.0
            self.horizontalSliderBsItem.setValue(oldValue)
            self.doubleSpinBoxBsItem.setValue(oldValue)

        self.callback()

    @undoable
    def doubleSpinBoxValueChangedCallback(self, value):
        '''
        '''
        plug = ''
        try:
            plug = self.plug
            cmds.setAttr(plug, (max(.0, value) / 100.0))
            if self.oppositePlug:
                plug = self.oppositePlug
                cmds.setAttr(plug, (abs(min(.0, value) / 100.0)))
            self.horizontalSliderBsItem.setValue(value)
        except:
            oldValue = cmds.getAttr(self.plug)
            oldValue *= 100.0
            self.horizontalSliderBsItem.setValue(oldValue)
            self.doubleSpinBoxBsItem.setValue(oldValue)

        self.callback()

    @undoable
    def setSliderValue(self, value):
        '''
        '''
        print 'sender:', self.sender()
        plug = ''
        try:
            plug = self.plug
            cmds.setAttr(plug, (max(.0, value) / 100.0))
            if self.oppositePlug:
                plug = self.oppositePlug
                cmds.setAttr(plug, (abs(min(.0, value) / 100.0)))
            self.horizontalSliderBsItem.setValue(value)
            self.doubleSpinBoxBsItem.setValue(value)
        except:
            oldValue = cmds.getAttr(self.plug)
            oldValue *= 100.0
            self.horizontalSliderBsItem.setValue(oldValue)
            self.doubleSpinBoxBsItem.setValue(oldValue)

        self.callback()

    def getSliderValue(self):
        '''
        '''
        return self.horizontalSliderBsItem.value()

    def setMinValueCallback(self, value):
        '''
        '''
        self.horizontalSliderBsItem.setMinimum(value)
        self.doubleSpinBoxBsItem.setMinimum(value)
        self.minimum = value

    def setMaxValueCallback(self, value):
        '''
        '''
        self.horizontalSliderBsItem.setMaximum(value)
        self.doubleSpinBoxBsItem.setMaximum(value)
        self.maximum = value

    def getMinValue(self):
        '''
        '''
        self.minimum = self.horizontalSliderBsItem.minimum()
        return self.minimum

    def getMaxValue(self):
        '''
        '''
        self.maximum = self.horizontalSliderBsItem.maximum()
        return self.maximum

    def callback(self):
        if callable(self.func):
            self.func()


class PaintBlendShapeWeightsTool(QFrame, Ui_FramePaintBlendShapeWeightsTool, QtUtils):
    '''
    Class that represent the weighting tools
    '''
    def __init__(self, blendShape, alias, paintButton, parent, parentLayout):
        QFrame.__init__(self, parent)
        self.setupUi(self)
        parentLayout.addWidget(self)

        if cmds.objExists(blendShape) and cmds.objectType(blendShape, isAType='blendShape'):
            self.blendShapeNode = blendShape
        else:
            raise ValueError('[PaintBlendShapeWeightsTool] Init error, the supplied node "{0}" does not exist or is not a blendShape'.format(blendShape))

        if alias not in blendShapeLib.getBlendShapeAliasAttrs(self.blendShapeNode):
            raise ValueError('[PaintBlendShapeWeightsTool] Init error, the supplied alias "{0}" is not part of blendShape {1}'.format(alias, blendShape))

        # UI update ( mainly icons set)
        #
        self.iconsPath = path.join(path.dirname(__file__), "icons")
        res = Ressources(self.iconsPath)
        size = QSize(32, 32)

        self.pushButtonGaussian.setText('')
        self.pushButtonGaussian.setIcon(res.icon('circleGauss'))
        self.pushButtonGaussian.setIconSize(size)

        self.pushButtonPoly.setText('')
        self.pushButtonPoly.setIcon(res.icon('circlePoly'))
        self.pushButtonPoly.setIconSize(size)

        self.pushButtonSolid.setText('')
        self.pushButtonSolid.setIcon(res.icon('circleSolid'))
        self.pushButtonSolid.setIconSize(size)

        self.pushButtonSquare.setText('')
        self.pushButtonSquare.setIcon(res.icon('rect'))
        self.pushButtonSquare.setIconSize(size)

        size = QSize(20, 20)

        self.pushButtonPickValue.setText('')
        self.pushButtonPickValue.setIcon(res.icon('colorPickIcon'))
        self.pushButtonPickValue.setIconSize(size)

        self.pushButtonBlackRedYellow.setText('')
        self.pushButtonBlackRedYellow.setIcon(res.icon('colorPresetBlackRedYellow'))
        self.pushButtonBlackRedYellow.setIconSize(size)

        self.pushButtonSpectrum.setText('')
        self.pushButtonSpectrum.setIcon(res.icon('colorPresetSpectrum'))
        self.pushButtonSpectrum.setIconSize(size)

        self.pushButtonGrayScale.setText('')
        self.pushButtonGrayScale.setIcon(res.icon('colorPresetGrayScale'))
        self.pushButtonGrayScale.setIconSize(size)

        # button groups creation
        #
        self.profilesGrp = QButtonGroup(self)
        self.profilesGrp.setObjectName("buttonGroupProfiles")
        self.profilesGrp.addButton(self.pushButtonGaussian)
        self.profilesGrp.addButton(self.pushButtonPoly)
        self.profilesGrp.addButton(self.pushButtonSolid)
        self.profilesGrp.addButton(self.pushButtonSquare)
        self.profilesGrp.setExclusive(True)

        self.paintOperationGrp = QButtonGroup(self)
        self.paintOperationGrp.setObjectName("buttonGroupPaintOperation")
        self.paintOperationGrp.addButton(self.radioButtonReplace)
        self.paintOperationGrp.addButton(self.radioButtonAdd)
        self.paintOperationGrp.addButton(self.radioButtonScale)
        self.paintOperationGrp.addButton(self.radioButtonSmooth)
        self.paintOperationGrp.setExclusive(True)

        self.colorPresetGrp = QButtonGroup(self)
        self.colorPresetGrp.setObjectName("buttonGroupColorPresetGrp")
        self.colorPresetGrp.addButton(self.pushButtonBlackRedYellow)
        self.colorPresetGrp.addButton(self.pushButtonSpectrum)
        self.colorPresetGrp.addButton(self.pushButtonGrayScale)
        self.colorPresetGrp.setExclusive(True)

        self.reflexionAxisGrp = QButtonGroup(self)
        self.reflexionAxisGrp.setObjectName('buttonGroupReflexionAxis')
        self.reflexionAxisGrp.addButton(self.radioButtonX)
        self.reflexionAxisGrp.addButton(self.radioButtonY)
        self.reflexionAxisGrp.addButton(self.radioButtonZ)
        self.reflexionAxisGrp.setExclusive(True)

        # Enter the artPaintBlendShapeCtx and regiter the context in the class
        #
        self.currentCtx = None
        try:
            mel.eval('ArtPaintBlendShapeWeightsTool')
            self.currentCtx = cmds.currentCtx()
        except:
            raise RuntimeError('[PaintBlendShapeWeightsTool] Unable to inialize the "artAttrBlendShapeContext" context')

        # frame collapse calllbacks
        #
        self.toolButtonBrush.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonBrush, self.frameBrush))
        self.collapseState(self.toolButtonBrush, self.frameBrush)

        self.toolButtonPaintWeights.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonPaintWeights, self.framePaintWeights))
        self.collapseState(self.toolButtonPaintWeights, self.framePaintWeights)

        self.toolButtonStroke.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonStroke, self.frameStroke))
        self.collapseState(self.toolButtonStroke, self.frameStroke)

        self.toolButtonDisplay.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonDisplay, self.frameDisplay))
        self.collapseState(self.toolButtonDisplay, self.frameDisplay)

        # brush part callbacks
        #
        self.horizontalSliderRadiusU.sliderMoved.connect(partial(self.sliderMovedCallback, self.horizontalSliderRadiusU, self.doubleSpinBoxRadiusU, 1000.0, self.changeUpperRadiusCallback, None, self.horizontalSliderRadiusL))
        self.horizontalSliderRadiusU.valueChanged.connect(partial(self.sliderValueChangeCallback, self.horizontalSliderRadiusU))
        self.doubleSpinBoxRadiusU.valueChanged.connect(partial(self.doubleSpinBoxValueChangedCallback, self.doubleSpinBoxRadiusU, self.horizontalSliderRadiusU, 1000.0, self.changeUpperRadiusCallback))

        self.horizontalSliderRadiusL.sliderMoved.connect(partial(self.sliderMovedCallback, self.horizontalSliderRadiusL, self.doubleSpinBoxRadiusL, 1000.0, self.changeLowerRadiusCallback, self.horizontalSliderRadiusU, None))
        self.horizontalSliderRadiusL.valueChanged.connect(partial(self.sliderValueChangeCallback, self.horizontalSliderRadiusL))
        self.doubleSpinBoxRadiusL.valueChanged.connect(partial(self.doubleSpinBoxValueChangedCallback, self.doubleSpinBoxRadiusL, self.horizontalSliderRadiusL, 1000.0, self.changeLowerRadiusCallback))

        self.horizontalSliderOpacity.sliderMoved.connect(partial(self.sliderMovedCallback, self.horizontalSliderOpacity, self.doubleSpinBoxOpacity, 10000.0, self.changeOpacityCallback, None, None))
        self.horizontalSliderOpacity.valueChanged.connect(partial(self.sliderValueChangeCallback, self.horizontalSliderOpacity))
        self.doubleSpinBoxOpacity.valueChanged.connect(partial(self.doubleSpinBoxValueChangedCallback, self.doubleSpinBoxOpacity, self.horizontalSliderOpacity, 10000.0, self.changeOpacityCallback))

        self.profilesGrp.buttonClicked.connect(partial(self.buttonGroupClickedCallback, self.profilesGrp))

        self.pushButtonGaussian.clicked.connect(partial(self.changeProfileTypeCallback, 'gaussian'))
        self.pushButtonPoly.clicked.connect(partial(self.changeProfileTypeCallback, 'poly'))
        self.pushButtonSolid.clicked.connect(partial(self.changeProfileTypeCallback, 'solid'))
        self.pushButtonSquare.clicked.connect(partial(self.changeProfileTypeCallback, 'square'))

        # paint part callbacks
        #
        self.radioButtonReplace.clicked.connect(partial(self.changePaintOperationCallback, 'replace'))
        self.radioButtonAdd.clicked.connect(partial(self.changePaintOperationCallback, 'add'))
        self.radioButtonScale.clicked.connect(partial(self.changePaintOperationCallback, 'scale'))
        self.radioButtonSmooth.clicked.connect(partial(self.changePaintOperationCallback, 'smooth'))

        self.paintOperationGrp.buttonClicked.connect(partial(self.buttonGroupClickedCallback, self.paintOperationGrp))

        self.horizontalSliderValue.sliderMoved.connect(partial(self.sliderMovedCallback, self.horizontalSliderOpacity, self.doubleSpinBoxValue, 10000.0, self.changeValueCallback, None, None))
        self.horizontalSliderValue.valueChanged.connect(partial(self.sliderValueChangeCallback, self.horizontalSliderValue))
        self.doubleSpinBoxValue.valueChanged.connect(partial(self.doubleSpinBoxValueChangedCallback, self.doubleSpinBoxValue, self.horizontalSliderValue, 10000.0, self.changeValueCallback))
        self.pushButtonPickValue.clicked.connect(self.pickColorClickedCallback)

        self.pushButtonFlood.clicked.connect(self.floodCallback)

        self.doubleSpinBoxValueMin.valueChanged.connect(partial(self.changeMinCallback, self.doubleSpinBoxValueMin, self.doubleSpinBoxValue, self.horizontalSliderValue, 10000.0))
        self.doubleSpinBoxValueMax.valueChanged.connect(partial(self.changeMaxCallback, self.doubleSpinBoxValueMax, self.doubleSpinBoxValue, self.horizontalSliderValue, 10000.0))

        self.checkBoxClampLower.stateChanged.connect(self.clampStateChanged)
        self.checkBoxClampUpper.stateChanged.connect(self.clampStateChanged)

        self.doubleSpinBoxClampValueLower.valueChanged.connect(self.clampValueLowerChanged)
        self.doubleSpinBoxClampValueUpper.valueChanged.connect(self.clampValueUpperChanged)

        self.checkBoxUseColorRamp.stateChanged.connect(self.useColorRampStateChanged)

        self.colorPresetGrp.buttonClicked.connect(partial(self.buttonGroupClickedCallback, self.colorPresetGrp))

        self.pushButtonBlackRedYellow.clicked.connect(partial(self.changeColorRampCallback, 'blackRedYellow'))
        self.pushButtonSpectrum.clicked.connect(partial(self.changeColorRampCallback, 'spectrum'))
        self.pushButtonGrayScale.clicked.connect(partial(self.changeColorRampCallback, 'grayScale'))

        # stroke part callbacks
        #
        self.checkBoxReflexion.stateChanged.connect(partial(self.changeStateReflexion, self.checkBoxReflexion))
        self.checkBoxReflectionAboutOrigin.stateChanged.connect(partial(self.changeStateReflexionOrigin, self.checkBoxReflectionAboutOrigin))

        self.reflexionAxisGrp.buttonClicked.connect(partial(self.buttonGroupClickedCallback, self.reflexionAxisGrp))

        self.radioButtonX.clicked.connect(partial(self.changeReflexionAxisCallback, 'x'))
        self.radioButtonY.clicked.connect(partial(self.changeReflexionAxisCallback, 'y'))
        self.radioButtonZ.clicked.connect(partial(self.changeReflexionAxisCallback, 'z'))

        # display part callbacks
        #
        self.checkBoxDrawBrush.stateChanged.connect(partial(self.changeDrawBrush, self.checkBoxDrawBrush))
        self.checkBoxDrawBrushWhilePainting.stateChanged.connect(partial(self.changeDrawBrushWhilePainting, self.checkBoxDrawBrushWhilePainting))
        self.checkBoxDrawBrushTangentOutline.stateChanged.connect(partial(self.changeDrawBrushTangentOutline, self.checkBoxDrawBrushTangentOutline))
        self.checkBoxDrawBrushFeedback.stateChanged.connect(partial(self.changeBrushFeedback, self.checkBoxDrawBrushFeedback))
        self.checkBoxShowWireframe.stateChanged.connect(partial(self.changeShowWireframe, self.checkBoxShowWireframe))

        self.checkBoxColorFeedback.stateChanged.connect(partial(self.changeColorfeedback, self.checkBoxColorFeedback))

        self.horizontalSliderMinColorFeedback.sliderMoved.connect(partial(self.sliderMovedCallback, self.horizontalSliderMinColorFeedback, self.doubleSpinBoxMinColorFeedback, 1000.0, self.changeMinColorFeedback, None, None))
        self.horizontalSliderMinColorFeedback.valueChanged.connect(partial(self.sliderValueChangeCallback, self.horizontalSliderMinColorFeedback))
        self.doubleSpinBoxMinColorFeedback.valueChanged.connect(partial(self.doubleSpinBoxValueChangedCallback, self.doubleSpinBoxMinColorFeedback, self.horizontalSliderMinColorFeedback, 1000.0, self.changeMinColorFeedback))

        self.horizontalSliderMaxColorFeedback.sliderMoved.connect(partial(self.sliderMovedCallback, self.horizontalSliderMaxColorFeedback, self.doubleSpinBoxMaxColorFeedback, 1000.0, self.changeMaxColorFeedback, None, None))
        self.horizontalSliderMaxColorFeedback.valueChanged.connect(partial(self.sliderValueChangeCallback, self.horizontalSliderMaxColorFeedback))
        self.doubleSpinBoxMaxColorFeedback.valueChanged.connect(partial(self.doubleSpinBoxValueChangedCallback, self.doubleSpinBoxMaxColorFeedback, self.horizontalSliderMaxColorFeedback, 1000.0, self.changeMaxColorFeedback))

        # Restore values of the UI should restore the context with the right settings
        #
        self.isOptionVarExistsForWidget(self.doubleSpinBoxRadiusU)
        self.isOptionVarExistsForWidget(self.horizontalSliderRadiusU)

        self.isOptionVarExistsForWidget(self.doubleSpinBoxRadiusL)
        self.isOptionVarExistsForWidget(self.horizontalSliderRadiusL)

        self.isOptionVarExistsForWidget(self.doubleSpinBoxOpacity)
        self.isOptionVarExistsForWidget(self.horizontalSliderOpacity)

        self.isOptionVarExistsForWidget(self.doubleSpinBoxValue)
        self.isOptionVarExistsForWidget(self.horizontalSliderValue)

        self.isOptionVarExistsForWidget(self.doubleSpinBoxValueMin)
        self.isOptionVarExistsForWidget(self.doubleSpinBoxValueMax)

        self.restoreClampState(defaultState='both')

        self.isOptionVarExistsForWidget(self.doubleSpinBoxClampValueLower)
        self.isOptionVarExistsForWidget(self.doubleSpinBoxClampValueUpper)

        self.isOptionVarExistsForWidget(self.checkBoxUseColorRamp)

        self.restoreButtonGroupCheck(self.profilesGrp, defaultIdChecked=-4)
        self.restoreButtonGroupCheck(self.colorPresetGrp, defaultIdChecked=-3)
        self.restoreButtonGroupCheck(self.paintOperationGrp, defaultIdChecked=-2)

        self.isOptionVarExistsForWidget(self.checkBoxReflexion)
        self.isOptionVarExistsForWidget(self.checkBoxReflectionAboutOrigin)

        self.restoreButtonGroupCheck(self.reflexionAxisGrp, defaultIdChecked=-2)

        self.isOptionVarExistsForWidget(self.checkBoxDrawBrush)

        self.isOptionVarExistsForWidget(self.checkBoxDrawBrushWhilePainting)
        self.isOptionVarExistsForWidget(self.checkBoxDrawBrushTangentOutline)
        self.isOptionVarExistsForWidget(self.checkBoxDrawBrushFeedback)
        self.isOptionVarExistsForWidget(self.checkBoxShowWireframe)
        self.isOptionVarExistsForWidget(self.checkBoxColorFeedback)

        self.isOptionVarExistsForWidget(self.doubleSpinBoxMinColorFeedback)
        self.isOptionVarExistsForWidget(self.horizontalSliderMinColorFeedback)

        self.isOptionVarExistsForWidget(self.doubleSpinBoxMaxColorFeedback)
        self.isOptionVarExistsForWidget(self.horizontalSliderMaxColorFeedback)

        # Create a callback that will capture artAttrCtx mel command and will update matching widget (radius, value...) in our custom paint Ui
        #
        self.uData = {"ID": None}
        self.uData["doubleSpinBoxRadiusU"] = self.doubleSpinBoxRadiusU
        self.uData["doubleSpinBoxRadiusL"] = self.doubleSpinBoxRadiusL
        self.uData["doubleSpinBoxValue"] = self.doubleSpinBoxValue
        self.uData["paintButton"] = paintButton

        try:
            id_ = MCommandMessage.addCommandCallback(self.updatePaintBlendShapeToolCallback, self.uData)
            self.uData["ID"] = id_
            print "UpdatePaintBlendShapeTool callback created!"
        except Exception, err:
            print err

        # Add the command to select the target to paint
        #
        mel.eval('source artAttrBlendShapeCallback.mel')
        mel.eval('artBlendShapeSelectTarget("artAttrCtx", "' + alias + '");')

    def closeEvent(self, *args):
        '''
        Capture the close event of the widget, will be reset the context to the selectSuperContext, and remove the callback
        '''
        # reset all the sliders of the blendShape to .0
        #
        try:
            if self.uData["ID"] is not None:
                MMessage.removeCallback(self.uData["ID"])
                self.uData["ID"] = None
                print "UpdatePaintBlendShapeTool callback removed!"
        except Exception, err:
            print err

        blendShapeLib.setBlendShapeAliasAttrsWeight(self.blendShapeNode, .0)
        cmds.setToolTo('selectSuperContext')

    def updatePaintBlendShapeToolCallback(self, cmd, userData):
        '''
        '''
        try:
            if cmds.currentCtx() == 'artAttrBlendShapeContext':
                if 'artAttrCtx "-q"' not in cmd:
                    return
                elif 'artAttrCtx "-q" "-radius"' in cmd:
                    radius = cmds.artBaseCtx(cmds.currentCtx(), q=True, radius=True)
                    userData["doubleSpinBoxRadiusU"].setValue(radius)
                elif 'artAttrCtx "-q" "-lowerradius"' in cmd:
                    lowerRadius = cmds.artBaseCtx(cmds.currentCtx(), q=True, lowerradius=True)
                    userData["doubleSpinBoxRadiusL"].setValue(lowerRadius)
                elif 'artAttrCtx "-q" "-value"' in cmd:
                    value = cmds.artAttrCtx(cmds.currentCtx(), query=True, value=True)
                    userData["doubleSpinBoxValue"].setValue(value)
            else:  # the artAttrBlendShapeContext has been left
                userData["paintButton"].setChecked(False)  # Unchecked the button and let the callbacks clean the tool
        except Exception:
            # print err
            MMessage.removeCallback(userData["ID"])
            print "Ui widget does not exist anymore, callback deleted!"

    def initPaintContext(self):
        '''
        '''
        pass

    def debugCallback(self, value):
        '''
        Print the value of a slider or a doubleSpinBox
        '''
        print '____________'
        print value

    def changeUpperRadiusCallback(self, value):
        '''
        Change the radius of the current artisantPaintContext
        '''
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, radius=value)

    def changeLowerRadiusCallback(self, value):
        '''
        Change the lower radius of the current artisantPaintContext
        '''
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, lowerradius=value)

    def changeOpacityCallback(self, value):
        '''
        Change the opacity of the current artisantPaintContext
        '''
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, opacity=value)

    def changeProfileTypeCallback(self, profile):
        '''
        '''
        validProfiles = ['gaussian', 'poly', 'solid', 'square']
        if self.currentCtx and profile in validProfiles:
            cmds.artAttrCtx(self.currentCtx, edit=True, stampProfile=profile)

    def changePaintOperationCallback(self, operation):
        '''
        '''
        validsOperations = {'replace': 'absolute', 'add': 'additive', 'scale': 'scale', 'smooth': 'smooth'}
        if self.currentCtx and operation in validsOperations:
            cmds.artAttrCtx(self.currentCtx, edit=True, selectedattroper=validsOperations[operation])
            if 'smooth' == operation:
                self.widgetValue.setEnabled(False)
            else:
                self.widgetValue.setEnabled(True)

    def pickColorClickedCallback(self):
        '''
        '''
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, pickValue=True)

    def changeValueCallback(self, value):
        '''
        Change the opacity of the current artisantPaintContext
        '''
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, value=value)

    def changeColorRampCallback(self, rampId):
        '''
        '''
        validRamps = {'blackRedYellow': '1,0,0,0.5,1,1,1,0,1,1,0,0,0,0,1', 'spectrum': '1,0,0,1,1,1,0.5,0,0.75,1,1,1,0,0.5,1,0,1,0,0.25,1,0,0,1,0,1', 'grayScale': '0.5,0.5,0.5,0.5,1,1,1,1,1,1,0,0,0,0,1'}
        if self.currentCtx and rampId in validRamps:
            cmds.artAttrCtx(self.currentCtx, edit=True, colorRamp=validRamps[rampId])

    def floodCallback(self):
        '''
        '''
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, clear=True)

    def changeMinCallback(self, minSpinBox, valueSpinBox, slider=None, multiplier=1.0, newMinimum=.0):
        '''
        '''
        if self.currentCtx:
            minSpinBoxObjectName = minSpinBox.objectName()
            oVar = minSpinBoxObjectName + 'OptionVar'
            cmds.optionVar(fv=(oVar, newMinimum))

            currentValue = valueSpinBox.value()
            if currentValue < newMinimum:
                valueSpinBox.setValue(newMinimum)

            valueSpinBox.setMinimum(newMinimum)

            if(cmds.control('artAttrMinMaxValue', q=True, exists=True)):
                cmds.floatFieldGrp('artAttrMinMaxValue', edit=True, value1=newMinimum)

            cmds.artAttrCtx(self.currentCtx, edit=True, minvalue=newMinimum)

            if isinstance(slider, QSlider):
                sliderCurrentValue = slider.value()
                if sliderCurrentValue < (newMinimum * multiplier):
                    slider.setValue((newMinimum * multiplier))

                slider.setMinimum((newMinimum * multiplier))

    def changeMaxCallback(self, maxSpinBox, valueSpinBox, slider=None, multiplier=1.0, newMaximum=1.0):
        '''
        '''
        if self.currentCtx:
            maxSpinBoxObjectName = maxSpinBox.objectName()
            oVar = maxSpinBoxObjectName + 'OptionVar'
            cmds.optionVar(fv=(oVar, newMaximum))

            currentValue = valueSpinBox.value()
            if currentValue > newMaximum:
                valueSpinBox.setValue(newMaximum)

            valueSpinBox.setMaximum(newMaximum)

            if(cmds.control('artAttrMinMaxValue', q=True, exists=True)):
                cmds.floatFieldGrp('artAttrMinMaxValue', edit=True, value2=newMaximum)

            cmds.artAttrCtx(self.currentCtx, edit=True, maxvalue=newMaximum)

            if isinstance(slider, QSlider):
                sliderCurrentValue = slider.value()
                if sliderCurrentValue > (newMaximum * multiplier):
                    slider.setValue((newMaximum * multiplier))

                slider.setMaximum((newMaximum * multiplier))

    def clampStateChanged(self, state):
        '''
        '''
        if self.currentCtx:
            clampValue = 'both'
            if self.checkBoxClampLower.isChecked() and self.checkBoxClampUpper.isChecked():
                clampValue = 'both'
            elif self.checkBoxClampLower.isChecked() and not self.checkBoxClampUpper.isChecked():
                clampValue = 'lower'
            elif not self.checkBoxClampLower.isChecked() and self.checkBoxClampUpper.isChecked():
                clampValue = 'upper'
            else:
                clampValue = 'none'

            # print('Clamp: {0}'.format(clampValue))
            cmds.artAttrCtx(self.currentCtx, edit=True, clamp=clampValue)

            cmds.optionVar(sv=('paintBlendShapeClampStateOptionVar', clampValue))

            checkBoxClampLowerName = self.checkBoxClampLower.objectName()
            oVar = checkBoxClampLowerName + 'OptionVar'
            cmds.optionVar(iv=(oVar, self.checkBoxClampLower.isChecked()))

            checkBoxClampUpperName = self.checkBoxClampUpper.objectName()
            oVar = checkBoxClampUpperName + 'OptionVar'
            cmds.optionVar(iv=(oVar, self.checkBoxClampUpper.isChecked()))

    def changeStateReflexion(self, checkBoxReflexion, state):
        '''
        '''
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, reflection=state)
            self.widgetReflectionOrigin.setEnabled(state)
            self.widgetReflectionAxis.setEnabled(state)

            oVar = checkBoxReflexion.objectName() + 'OptionVar'
            cmds.optionVar(iv=(oVar, state))

    def changeStateReflexionOrigin(self, checkBoxReflexionOrigin, state):
        '''
        '''
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, reflectionaboutorigin=state)

            oVar = checkBoxReflexionOrigin.objectName() + 'OptionVar'
            cmds.optionVar(iv=(oVar, state))

    def changeReflexionAxisCallback(self, axis):
        '''
        '''
        validsAxis = {'x': 'x', 'X': 'x', 'y': 'y', 'Y': 'y', 'z': 'z', 'Z': 'z'}
        if self.currentCtx and axis in validsAxis:
            cmds.artAttrCtx(self.currentCtx, edit=True, ra=validsAxis[axis])

    def restoreClampState(self, defaultState='both'):
        '''
        Restore to the current context the clamp state saved in the optionVars
        '''
        oVar = 'paintBlendShapeClampStateOptionVar'
        clampValue = defaultState
        if cmds.optionVar(exists=oVar):
            clampValue = cmds.optionVar(query=oVar)

        clampValues = {'none': (False, False), 'lower': (True, False), 'upper': (False, True), 'both': (True, True)}

        self.checkBoxClampLower.setChecked(clampValues[clampValue][0])
        self.checkBoxClampUpper.setChecked(clampValues[clampValue][1])

        cmds.artAttrCtx(self.currentCtx, edit=True, clamp=clampValue)

    def useColorRampStateChanged(self, state):
        '''
        '''
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, useColorRamp=state)

            oVar = self.checkBoxUseColorRamp.objectName() + 'OptionVar'
            cmds.optionVar(iv=(oVar, state))

            self.widgetColorRamps.setEnabled(state)

    def clampValueLowerChanged(self, minValue):
        '''
        '''
        if self.currentCtx:
            if self.checkBoxClampLower.isChecked():
                cmds.artAttrCtx(self.currentCtx, edit=True, clamplower=minValue)

            if cmds.control('artAttrClampField', exists=True):
                cmds.floatFieldGrp('artAttrClampField', edit=True, value1=minValue)

            oVar = self.doubleSpinBoxClampValueLower.objectName() + 'OptionVar'
            cmds.optionVar(fv=(oVar, minValue))

    def clampValueUpperChanged(self, maxValue):
        '''
        '''
        if self.currentCtx:
            if self.checkBoxClampUpper.isChecked():
                cmds.artAttrCtx(self.currentCtx, edit=True, clampupper=maxValue)

            if cmds.control('artAttrClampField', exists=True):
                cmds.floatFieldGrp('artAttrClampField', edit=True, value2=maxValue)

            oVar = self.doubleSpinBoxClampValueUpper.objectName() + 'OptionVar'
            cmds.optionVar(fv=(oVar, maxValue))

    def doubleSpinBoxValueChangedCallback(self, spinBox, slider=None, multiplier=1, callback=None, value=0):
        '''
        Generic callback for a combo doubleSpinBox/slider with the possibility to call a func with the value as parameter
        '''
        doubleSpinBoxName = self.retreiveAttributeSID(spinBox)
        oVar = doubleSpinBoxName + 'OptionVar'
        cmds.optionVar(fv=(oVar, value))

        newValue = math.floor(float(value) * multiplier)
        if isinstance(slider, QSlider):
            slider.setValue(newValue)

        if callable(callback):
            callback(value)

    def sliderMovedCallback(self, slider, doubleSpinBox=None, divider=1, callback=None, driveMin=None, driveMax=None, value=0):
        '''
        Generic callback for a combo doubleSpinBox/slider with the possibility to call a func with the value as parameter
        '''
        sliderName = self.retreiveAttributeSID(slider)
        oVar = sliderName + 'OptionVar'
        cmds.optionVar(fv=(oVar, value))

        newValue = float(value) / divider
        if isinstance(doubleSpinBox, QDoubleSpinBox):
            doubleSpinBox.setValue(newValue)  # Will call the callback
        elif callable(callback):  # In the case where no doubleSpinBox has been supplied, we must call the callback here
            callback(newValue)

        if isinstance(driveMin, QSlider):
            driveMin.setMinimum(value)

        if isinstance(driveMax, QSlider):
            driveMax.setMaximum(value)

    # display callbacks
    #
    def changeDrawBrush(self, checkBoxDrawBrush, state):
        """Change the draw brush state of the paint blendShape context
        """
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, outline=state)
            self.widgetBrush.setEnabled(state)

            oVar = checkBoxDrawBrush.objectName() + 'OptionVar'
            cmds.optionVar(iv=(oVar, state))

    def changeDrawBrushWhilePainting(self, checkBoxDrawBrushWhilePainting, state):
        """Change the draw brush while painting state of the paint blendShape context
        """
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, outwhilepaint=state)

            oVar = checkBoxDrawBrushWhilePainting.objectName() + 'OptionVar'
            cmds.optionVar(iv=(oVar, state))

    def changeDrawBrushTangentOutline(self, checkBoxDrawBrushTangentOutline, state):
        """Change the draw brush tangent outline state of the paint blendShape context
        """
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, tangentOutline=state)

            oVar = checkBoxDrawBrushTangentOutline.objectName() + 'OptionVar'
            cmds.optionVar(iv=(oVar, state))

    def changeBrushFeedback(self, checkBoxDrawBrushFeedback, state):
        """Change the brush feedback state of the paint blendShape context
        """
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, brushfeedback=state)

            oVar = checkBoxDrawBrushFeedback.objectName() + 'OptionVar'
            cmds.optionVar(iv=(oVar, state))

    def changeShowWireframe(self, checkBoxShowWireframe, state):
        """Change the show wireframe state of the paint blendShape context
        """
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, showactive=state)

            oVar = checkBoxShowWireframe.objectName() + 'OptionVar'
            cmds.optionVar(iv=(oVar, state))

    def changeColorfeedback(self, checkBoxColorFeedback, state):
        """Change the color feedback state of the paint blendShape context
        """
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, colorfeedback=state)

            oVar = checkBoxColorFeedback.objectName() + 'OptionVar'
            cmds.optionVar(iv=(oVar, state))

    def changeMinColorFeedback(self, value):
        """Change the low color range feedback state of the paint blendShape context
        """
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, colorrangelower=value)

    def changeMaxColorFeedback(self, value):
        """Change the high color range feedback state of the paint blendShape context
        """
        if self.currentCtx:
            cmds.artAttrCtx(self.currentCtx, edit=True, colorrangeupper=value)










