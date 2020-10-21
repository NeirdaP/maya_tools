'''
Created on 14 mai 2015

@author: ogeorges
'''
from functools import partial
from maya import cmds
from maya import mel
import os

from uas.common.ui.qt_abstraction import Qt, QCoreApplication
from uas.common.ui.qt_abstraction import QComboBox, QLineEdit, QListWidget, QListWidgetItem, \
    QMenu, QCursor, QActionGroup, QListView, QCheckBox

import maya.OpenMaya as openMaya
import os.path as path
from core import control
from foundations import typeLib, openMayaUtils, attributeLib, animLib, dgLib
from foundations.decorators import undoable
from foundations.guiLib import QtUtils, Ressources, actionGroupCheckedAction

__refactor_date__ = 20180616
__refactor_author__ = "Juline"

class PoseItem(QListWidgetItem):
    """
    """
    def __init__(self, data, parent):
        QListWidgetItem.__init__(self, parent)

        self.iconsPath = os.path.join(os.path.dirname(__file__), "icons")
        res = Ressources(self.iconsPath)
        self.poseIcon = res.icon('rabbidFace')

        self.posePath = data
        self.folder = os.path.dirname(self.posePath)
        self.filename = os.path.basename(self.posePath)
        self.poseName = os.path.splitext(self.filename)[0]

    def data(self, role=Qt.DisplayRole):
        if role in [Qt.DisplayRole, Qt.EditRole]:
            return self.poseName
        if role == Qt.DecorationRole:
            return self.poseIcon
        if role == Qt.ToolTipRole:
            return self.poseName
        else:
            return QListWidgetItem.data(self, role)


class PosesListWidget(QListWidget, QtUtils):
    """Class to handle the Poses on the disk
    """
    def __init__(self, parent=None):
        '''
        '''
        QListWidget.__init__(self, parent)

        self.progressBarPoses = None
        self.lineEditPoseFolder = None
        self.ittWidget = None
        self.ottWidget = None
        self.preInfinityWidget = None
        self.postInfinityWidget = None
        self.staticCurves = None

        self.posesFolder = ''
        self.pushButtonSavePose = None
        self.pushButtonLoadPose = None
        self.cg = None
        self.driverPlug = None

        self.refreshMode = 'Icon mode'
        # UI update
        #
        self.iconsPath = path.join(path.dirname(__file__), "icons")
        self.res = Ressources(self.iconsPath)
        # callbacks
        #
        self.itemDoubleClicked.connect(self.loadControlGroupPoseCallback)

        # menu contextuels
        #
        # Add contextMenu treeWidgetControlGroups
        #
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.menuContextListWidgetPose)

    def menuContextListWidgetPose(self, point):
        '''
        '''
        iconActionChooseFolder = self.res.icon('chooseFolder')
        iconActionLoadPose = self.res.icon('open')
        iconActionRefresh = self.res.icon('refresh')

        listWidgetPoseMenu = QMenu(self)
        actionChooseFolder = listWidgetPoseMenu.addAction('Choose folder')
        actionChooseFolder.triggered.connect(partial(self.chooseFileCallback, self.lineEditPoseFolder, '*.pose', 'Choose Poses Folder', 3))
        actionChooseFolder.setIcon(iconActionChooseFolder)

        actionLoadPose = listWidgetPoseMenu.addAction('Load')
        actionLoadPose.triggered.connect(self.loadControlGroupPoseCallback)
        actionLoadPose.setIcon(iconActionLoadPose)

        listWidgetPoseMenu.addSeparator()

        actionRefresh = listWidgetPoseMenu.addAction('refresh')
        actionRefresh.triggered.connect(self.refreshPosesList)
        actionRefresh.setIcon(iconActionRefresh)

        listWidgetPoseMenu.addSeparator()

        actionIconMode = listWidgetPoseMenu.addAction('Icon mode')
        actionIconMode.setCheckable(True)

        actionListMode = listWidgetPoseMenu.addAction('List mode')
        actionListMode.setCheckable(True)

        modeGroup = QActionGroup(self)
        modeGroup.addAction(actionIconMode)
        modeGroup.addAction(actionListMode)
        modeGroup.setExclusive(True)

        if self.refreshMode == 'Icon mode':
            actionIconMode.setChecked(True)
        elif self.refreshMode == 'List mode':
            actionListMode.setChecked(True)

        modeGroup.triggered.connect(partial(actionGroupCheckedAction, modeGroup, 'refreshMode', self))

        actionIconMode.triggered.connect(self.refreshPosesList)
        actionListMode.triggered.connect(self.refreshPosesList)

        listWidgetPoseMenu.exec_(QCursor.pos())

    def refreshPosesListCallback(self, lineEditPosesFolder=None, *args):
        """Refresh the poses list
        :param path poses folder: the folder where the poses are stored
        """
        if isinstance(lineEditPosesFolder, QLineEdit):
            self.posesFolder = lineEditPosesFolder.text()
            self.refreshPosesList()

    def refreshPosesList(self):
        """
        """
        # print '\nrefreshMode: ' + self.refreshMode
        if self.posesFolder:
            self.clear()
            self.clearPropertyFlags()
            if self.refreshMode == 'Icon mode':
                self.setViewMode(QListView.IconMode)
                self.setAlternatingRowColors(False)
                self.setWrapping(True)
            elif self.refreshMode == 'List mode':
                self.setViewMode(QListView.ListMode)
                self.setAlternatingRowColors(True)
                self.setWrapping(False)

            if os.path.isdir(self.posesFolder):
                # print 'Refresh pose folder...'
                for f in os.listdir(self.posesFolder):
                    if f.endswith('.pose'):
                        pathData = os.path.join(self.posesFolder, f)
                        poseItem = PoseItem(pathData, self)
                        self.addItem(poseItem)

    def pickDriverCallback(self, lineEdit, *args):
        """Method to retreive a plug from the channelBox, store it on a lineEdit
        :param QLineEdit lineEdit: Qt lineEdit to store the information
        :return plug
        :rtyp: str
        """
        driverPlug = ''
        plugs = mel.eval('selectedChannelBoxPlugs();')
        if plugs:
            driverPlug = plugs[0]
            node = attributeLib.nodeFromPlug(driverPlug)
            if control.isControl(node):
                c = control.Control(node)
                cg = c.getControlGroup()
                if cg:
                    cmds.confirmDialog(title='Driver Plug', message='The node {0} is member of the control group {1},\nselect a driver that is not a control node.'.format(node, cg.getControlGroupName()), button=['Ok'], defaultButton='Ok', dismissString='Ok', icon='critical')
                    lineEdit.setText('')
                    return

            lineEdit.setText(driverPlug)
            self.driverPlug = driverPlug

        return driverPlug

    @undoable
    def selectDriverCallback(self, lineEdit):
        """Method to select the driver node stored on a lineEdit
        :param QLineEdit lineEdit: Qt lineEdit to store the information
        :return Maya node
        :rtyp: str
        """
        driverNode = ''
        if isinstance(lineEdit, QLineEdit):
            driverPlug = lineEdit.text()
            if driverPlug:
                driverNode = attributeLib.nodeFromPlug(driverPlug)
                if cmds.objExists(driverNode):
                    cmds.select(driverNode)

        return driverNode

    @undoable
    def resetDriverCallback(self, lineEdit):
        """Method to reset the driver channel to its default value
        :param QLineEdit lineEdit: Qt lineEdit where the driver name is stored
        """
        if isinstance(lineEdit, QLineEdit):
            driverPlug = lineEdit.text()
            if driverPlug:
                node = attributeLib.nodeFromPlug(driverPlug)
                attributes = cmds.listAttr(node, v=True, k=True, leaf=True, scalar=True) or []
                for attr in attributes:
                    driverPlug = node + '.' + attr
                    default = cmds.attributeQuery(attr, n=node, listDefault=True)[0]
                    try:
                        cmds.setAttr(driverPlug, default)
                    except:
                        raise

    def pickCgCallback(self, lineEdit, *args):
        """Method to retreive a cg from a selection, store it on a lineEdit
        :param QLineEdit lineEdit: Qt lineEdit to store the information
        :return controlGroup
        :rtyp: str
        """
        controlGroup = ''
        selection = cmds.ls(sl=True)
        if selection:
            networks = cmds.ls(selection, type='network') or []
            if networks:
                for nd in networks:
                    if typeLib.ObjectType(nd).isOfType('controlGroup'):
                        controlGroup = nd
                        lineEdit.setText(controlGroup)
                        break
            if not cmds.objExists(controlGroup):
                ofromNode = openMayaUtils.getMObject(selection[-1])
                dgIt = openMaya.MItDependencyGraph(ofromNode, openMaya.MFn.kAffect, openMaya.MItDependencyGraph.kDownstream, openMaya.MItDependencyGraph.kDepthFirst, openMaya.MItDependencyGraph.kNodeLevel)
                if not dgIt.isDone():
                    currentItem = dgIt.currentItem()
                    if not currentItem.isNull():
                        depFn = openMaya.MFnDependencyNode(currentItem)
                        network = depFn.name()
                        if typeLib.ObjectType(network).isOfType('controlGroup'):
                            controlGroup = network
                            lineEdit.setText(controlGroup)

        if controlGroup:
            self.cg = control.ControlGroup(controlGroup)

        return controlGroup

    @undoable
    def selectControlGroupCallback(self, lineEdit):
        """Method to select the driver node stored on a lineEdit
        :param QLineEdit lineEdit: Qt lineEdit where the cg name is stored
        """
        if isinstance(lineEdit, QLineEdit):
            controlGroup = lineEdit.text()
            if controlGroup:
                if cmds.objExists(controlGroup):
                    cmds.select(controlGroup)

    @undoable
    def goToBindPoseControlGroupCallBack(self, lineEdit):
        """Go to the saved bindPose of the selected control groups
        :param QLineEdit lineEdit: Qt lineEdit to store the information
        """
        if isinstance(lineEdit, QLineEdit):
            controlGroup = lineEdit.text()
            if controlGroup:
                cg = control.ControlGroup(controlGroup)
                cg.goToBindPoseCg(progressBar=self.progressBarPoses)

    @undoable
    def createPoseCgCallback(self):
        """Callback to create a pose on all the pose nodes of a cg group
        """
        if self.cg:
            if self.driverPlug:
                if attributeLib.checkPlug(self.driverPlug):
                    ctrlSet = self.cg.getControlSet('ctrlSet')
                    driverNode = attributeLib.nodeFromPlug(self.driverPlug)
                    if dgLib.isMemberOfSets(driverNode, theSets=(ctrlSet,)):
                        cmds.confirmDialog(title='Create Control Group Pose', icon='critical', message="The Driver node can't be in the same control group as the driven nodes", button='OK', defaultButton='OK')
                    else:
                        inTangentType = 'linear'
                        outTangentType = 'linear'
                        preInfinity = 'Constant'
                        postInfinity = 'Constant'
                        if self.ittWidget and isinstance(self.ittWidget, QComboBox):
                            inTangentType = self.ittWidget.currentText()
                        if self.ottWidget and isinstance(self.ottWidget, QComboBox):
                            outTangentType = self.ottWidget.currentText()
                        if self.preInfinityWidget and isinstance(self.preInfinityWidget, QComboBox):
                            preInfinity = self.preInfinityWidget.currentText()
                        if self.postInfinityWidget and isinstance(self.postInfinityWidget, QComboBox):
                            postInfinity = self.postInfinityWidget.currentText()
                        if self.staticCurves and isinstance(self.staticCurves, QCheckBox):
                            staticCurves = self.staticCurves.isChecked()

                        print 'SUCEUSEEEE'
                        self.cg.createPoseCg(self.driverPlug, relative=False, staticCurves=staticCurves, inTangentType=inTangentType, outTangentType=outTangentType, preInfinity=preInfinity, postInfinity=postInfinity, progressBar=None, verbose=False)
                        cmds.select(attributeLib.nodeFromPlug(self.driverPlug))
                else:
                    cmds.confirmDialog(title='Create Control Group Pose', icon='critical', message='The driver plug {0} does not exist'.format(self.driverPlug), button='OK', defaultButton='OK')
            else:
                cmds.confirmDialog(title='Create Control Group Pose', icon='critical', message='You must specify a valid driver plug', button='OK', defaultButton='OK')
        else:
            cmds.confirmDialog(title='Create Control Group Pose', icon='critical', message='You must specify a valid control group', button='OK', defaultButton='OK')

    @undoable
    def restorePoseCgCallback(self):
        """Callback to restore the current pose values on the control and reset pose transformation
        """
        if self.cg:
            self.cg.restorePoseCg(progressBar=self.progressBarPoses, verbose=False)
        else:
            cmds.confirmDialog(title='Restore Control Group Pose', icon='critical', message='You must specify a valid control group', button='OK', defaultButton='OK')

    @undoable
    def storePoseCgCallback(self):
        """Callback to store the current control values on the pose nodes and reset control transformation
        """
        if self.cg:
            self.cg.storePoseCg(False, progressBar=self.progressBarPoses, verbose=False)
        else:
            cmds.confirmDialog(title='Store Control Group Pose', icon='critical', message='You must specify a valid control group', button='OK', defaultButton='OK')

    @undoable
    def removePoseCgCallback(self):
        """Callback to remove a pose (driverPlug) for a cg
        """
        if self.cg:
            if self.driverPlug:
                if attributeLib.checkPlug(self.driverPlug):
                    self.cg.removePoseCg(self.driverPlug, progressBar=self.progressBarPoses, verbose=False)
                else:
                    cmds.confirmDialog(title='Remove Control Group Pose', icon='critical', message='The driver plug {0} does not exist'.format(self.driverPlug), button='OK', defaultButton='OK')
            else:
                cmds.confirmDialog(title='Remove Control Group Pose', icon='critical', message='You must specify a valid driver plug', button='OK', defaultButton='OK')
        else:
            cmds.confirmDialog(title='Remove Control Group Pose', icon='critical', message='You must specify a valid control group', button='OK', defaultButton='OK')

    @undoable
    def mirrorPoseCgCallback(self, direction, flip):
        """Callback to mirror a pose for a cg
        """
        if self.cg:
            self.cg.mirrorPoseCg(restorePose=True, direction=direction, flip=flip, progressBar=self.progressBarPoses, verbose=False)
        else:
            cmds.confirmDialog(title='Mirror/flip Control Group Pose', icon='critical', message='You must specify a valid control group', button='OK', defaultButton='OK')

    @undoable
    def goToPose(self, direction):
        """Callback to go to the next or previous pose of the driver
        :param str direction: next or previous
        """
        if self.driverPlug:
            if attributeLib.checkPlug(self.driverPlug):
                driver = attributeLib.nodeFromPlug(self.driverPlug)
                attribute = attributeLib.attributeFromPlug(self.driverPlug)
                animLib.nextDrivenAdvance(driver, attribute, direction=direction)

    def saveControlGroupPoseCallback(self):
        """
        Save the pose stored in the control group for the current driver
        """
        if self.cg:
            if self.driverPlug:
                if attributeLib.checkPlug(self.driverPlug):
                    filenames = cmds.fileDialog2(caption='Save ControlGroup Pose', startingDirectory=self.posesFolder, fileFilter='*.pose', fileMode=0, dialogStyle=2, okCaption='Save')
                    if filenames:
                        filename = filenames[0]
                        self.posesFolder = path.dirname(filename)
                        cgPose = control.CgPose(self.cg)
                        cgPose.readCgPose(driverPlug=self.driverPlug, fromControls=False, progressBar=self.progressBarPoses, verbose=False)
                        cgPose.saveCgPose(filename, verbose=False)
                        self.refreshPosesList()
                else:
                    cmds.confirmDialog(title='Save ControlGroup Pose', icon='critical', message='The driver plug {0} does not exist'.format(self.driverPlug), button='OK', defaultButton='OK')
            else:
                cmds.confirmDialog(title='Save ControlGroup Pose', icon='critical', message='You must specify a valid driver plug', button='OK', defaultButton='OK')
        else:
            cmds.confirmDialog(title='Save ControlGroup Pose', icon='critical', message='You must specify a valid control group', button='OK', defaultButton='OK')

    @undoable
    def loadControlGroupPoseCallback(self):
        """
        load the pose from the file to the control group for the current driver
        """
        if self.cg:
            if self.driverPlug:
                if attributeLib.checkPlug(self.driverPlug):
                    selectedItems = self.selectedItems()
                    if selectedItems:
                        poseItem = selectedItems[0]
                        filename = poseItem.posePath
                        self.posesFolder = path.dirname(filename)
                        cgPose = control.CgPose(self.cg)
                        cgPose.loadCgPose(filename, verbose=False)
                        cgPose.writeCgPose(driverPlug=self.driverPlug, toControls=False, progressBar=self.progressBarPoses, verbose=False)
                else:
                    cmds.confirmDialog(title='Save ControlGroup Pose', icon='critical', message='The driver plug {0} does not exist'.format(self.driverPlug), button='OK', defaultButton='OK')
            else:
                cmds.confirmDialog(title='Save ControlGroup Pose', icon='critical', message='You must specify a valid driver plug', button='OK', defaultButton='OK')
        else:
            cmds.confirmDialog(title='Save ControlGroup Pose', icon='critical', message='You must specify a valid control group', button='OK', defaultButton='OK')








































