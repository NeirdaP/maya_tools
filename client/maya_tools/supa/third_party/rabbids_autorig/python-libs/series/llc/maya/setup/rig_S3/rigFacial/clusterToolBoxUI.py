# -*- coding: utf-8 -*-
'''
Created on 5 août 2015

@author: ogeorges
'''
from functools import partial
from maya import cmds
from maya.OpenMayaUI import MQtUtil
from maya.api.OpenMaya import MGlobal
from maya.OpenMaya import MCommandMessage, MMessage
from os import path

from uas.common.ui.qt_abstraction import Qt, QSize
from uas.common.ui.qt_abstraction import QMainWindow, QWidget, QButtonGroup, QMenu, QCursor, QListWidgetItem
import shiboken2 as shiboken

import maya.mel as mel
from clusterToolBox import Ui_clusterToolBox
from foundations import clusterLib, dagLib, dgLib, attributeLib
from foundations.decorators import undoable
from foundations.guiLib import QtUtils, Ressources
from series.llc.maya.setup.rig_S3.rigFacial import weightsToolsUI


__author__ = 'Olivier Georges'
__copyright__ = 'Copyright (C) 2015 - UBISOFT MOTION PICTURES'
__maintainer__ = 'Olivier Georges'
__email__ = 'olivier.georges@ubisoft.com'
__status__ = 'Alpha 0.1'
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class ClusterToolBoxUI(QWidget, Ui_clusterToolBox, QtUtils):
    '''
    Class that represent the weighting tools
    '''
    def __init__(self, parent=None):
        """
        :param parent: The widget parent
        """
        parent = parent or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QWidget.__init__(self, parent)
        self.setupUi(self)
        if isinstance(parent, QMainWindow):
            self.setWindowFlags(Qt.Window)

        # class data
        #
        self.uData = {'ID': None}
        self.uData['paintButton'] = self.pushButtonPaint
        self.uData['memberShipButton'] = self.pushButtonEditMemberShip

        # UI update
        #
        # button groups creation
        #
        self.deformerTypeGrp = QButtonGroup(self)
        self.deformerTypeGrp.setObjectName('buttonGroupDeformerType')
        self.deformerTypeGrp.addButton(self.radioButtonCluster)
        self.deformerTypeGrp.addButton(self.radioButtonSoftMod)
        self.deformerTypeGrp.setExclusive(True)

        self.memberShipModeGrp = QButtonGroup(self)
        self.memberShipModeGrp.addButton(self.radioButtonComponents)
        self.memberShipModeGrp.addButton(self.radioButtonObjects)

        self.toolGrp = QButtonGroup(self)
        self.toolGrp.setExclusive(False)
        self.toolGrp.setObjectName('buttonGroupTool')
        self.toolGrp.addButton(self.pushButtonPaint)
        self.toolGrp.addButton(self.pushButtonEditMemberShip)

        # Icon path
        #
        self.iconsPath = path.join(path.dirname(__file__), "icons")
        res = Ressources(self.iconsPath)
        self.setWindowIcon(res.icon('clusterize'))

        self.pushButtonCreateCluster.setIcon(res.icon('clusterize'))
        self.pushButtonRootCluster.setIcon(res.icon('rootClusterizedControl'))
        self.pushButtonAddComponent.setIcon(res.icon('add'))
        self.pushButtonRemoveComponent.setIcon(res.icon('remove'))
        self.pushButtonRefreshMemberShip.setIcon(res.icon('refresh'))
        self.pushButtonGetSceneComponentSel.setIcon(res.icon('getComponents'))
        self.pushButtonLaunchWeightTools.setIcon(res.icon('exportImportWeights'))

        self.pushButtonPaint.setText('')
        self.pushButtonPaint.setIcon(res.icon('paintCluster'))
        size = QSize(32, 32)
        self.pushButtonPaint.setIconSize(size)

        self.pushButtonEditMemberShip.setText('')
        self.pushButtonEditMemberShip.setIcon(res.icon('setEdit'))
        self.pushButtonEditMemberShip.setIconSize(size)
        # Create the frame callback
        #
        self.toolButtonClusters.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonClusters, self.frameClusters))
        self.collapseState(self.toolButtonClusters, self.frameClusters)

        self.toolButtonMemberShip.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonMemberShip, self.frameMemberShip))
        self.collapseState(self.toolButtonMemberShip, self.frameMemberShip)
        # self.setCollapseState(self.toolButtonMemberShip, self.frameMemberShip, True)

        # create the buttons callback
        #
        # create / root part
        #
        self.pushButtonPickHandle.clicked.connect(partial(self.pickHandleCallback, self.lineEditHandle))
        self.pushButtonCreateCluster.clicked.connect(partial(self.createClusterCallback, self.lineEditHandle))

        self.pushButtonpickRoot.clicked.connect(partial(self.pickRootCallback, self.lineEditRoot))
        self.pushButtonRootCluster.clicked.connect(partial(self.rootClusterCallback, self.lineEditHandle, self.lineEditRoot))

        # membership part
        #
        self.listWidgetMemberShip.itemSelectionChanged.connect(self.memberShipSelectionChangedCallback)
        self.checkBoxAutoSelect.stateChanged.connect(self.autoSelectStateChangedCallback)

        self.pushButtonAddComponent.clicked.connect(self.addComponentsCallback)
        self.pushButtonRemoveComponent.clicked.connect(self.removeComponentsCallback)
        self.pushButtonRefreshMemberShip.clicked.connect(self.refreshMemberShipCallback)
        self.pushButtonGetSceneComponentSel.clicked.connect(self.getSceneComponentSelectionCallback)
        self.pushButtonLaunchWeightTools.clicked.connect(self.launchWeightToolsCallback)

        self.memberShipModeGrp.buttonClicked.connect(self.memberShipModeCallback)

        self.toolGrp.buttonClicked.connect(self.toolButtonClickedCallback)

        self.pushButtonPaint.clicked.connect(self.paintCallback)
        self.pushButtonEditMemberShip.clicked.connect(self.editMemberShipCallback)

        # add a contextual menu on the memberShip listWidget
        #
        # Add contextMenu to treeWidgetSourceTargets
        #
        self.listWidgetMemberShip.setContextMenuPolicy(Qt.CustomContextMenu)
        self.listWidgetMemberShip.customContextMenuRequested.connect(self.menuContextMemberShip)

    def menuContextMemberShip(self, point):
        """
        Contextual menu for the membership listWidget
        """
        menu = QMenu(self)

        handle = self.lineEditHandle.text()
        cluster = ''
        if cmds.objExists(handle):
            clusters = clusterLib.getClusterFromHandle(handle)
            if clusters:
                cluster = clusters[0]

        action = menu.addAction("Refresh memberShip")
        action.triggered.connect(self.refreshMemberShipCallback)
        if not cmds.objExists(handle) or not cmds.objExists(cluster):
            action.setEnabled(False)

        menu.addSeparator()

        action = menu.addAction("Add component(s)")
        action.triggered.connect(self.addComponentsCallback)
        components = cmds.filterExpand(ex=True, sm=(31, 28, 36, 47, 46)) or []
        if not components or (not cmds.objExists(handle) or not cmds.objExists(cluster)):
            action.setEnabled(False)

        action = menu.addAction("Remove component(s)")
        action.triggered.connect(self.removeComponentsCallback)
        members = self.listWidgetMemberShip.selectedItems()
        if not members or (not cmds.objExists(handle) or not cmds.objExists(cluster)):
            action.setEnabled(False)

        menu.addSeparator()

        action = menu.addAction("Select component(s)")
        action.triggered.connect(self.selectMembersCallback)
        members = self.listWidgetMemberShip.selectedItems()
        if not members or (not cmds.objExists(handle) or not cmds.objExists(cluster)):
            action.setEnabled(False)

        action = menu.addAction("Select object(s)")
        action.triggered.connect(self.selectObjectsCallback)
        members = self.listWidgetMemberShip.selectedItems()
        if not members or (not cmds.objExists(handle) or not cmds.objExists(cluster)):
            action.setEnabled(False)

        action = menu.addAction("Get scene component selection")
        action.triggered.connect(self.getSceneComponentSelectionCallback)
        count = self.listWidgetMemberShip.count()
        if not count or (not cmds.objExists(handle) or not cmds.objExists(cluster)):
            action.setEnabled(False)

        menu.addSeparator()

        action = menu.addAction("Prune cluster")
        action.triggered.connect(self.pruneClusterCallback)
        if not cmds.objExists(handle) or not cmds.objExists(cluster):
            action.setEnabled(False)

        menu.addSeparator()

        action = menu.addAction("Fix geomMatrix")
        action.triggered.connect(self.fixGeomMatrixCallback)
        if not cmds.objExists(handle) or not cmds.objExists(cluster):
            action.setEnabled(False)

        action = menu.addAction("CleanUp deformer")
        action.triggered.connect(self.cleanUpDeformerCallback)
        if not cmds.objExists(handle) or not cmds.objExists(cluster):
            action.setEnabled(False)

        menu.exec_(QCursor.pos())

    def pickHandleCallback(self, lineEditHandle):
        """
        Callback to store the handle node
        :param QLineEdit lineEditHandle: the QLineEdit to store the handle name
        """
        selection = cmds.ls(sl=True, tr=True) or []
        if selection:
            handle = selection[-1]
            lineEditHandle.setText(handle)

            clusters = clusterLib.getClusterFromHandle(handle)
            if clusters:
                cluster = clusters[0]
                nodeType = cmds.nodeType(cluster)
                if nodeType == 'cluster':
                    self.radioButtonCluster.setChecked(True)
                elif nodeType == 'softMod':
                    self.radioButtonSoftMod.setChecked(True)

            self.lineEditRoot.setText('')
            self.refreshMemberShip(handle)
            root = clusterLib.getClusterRoot(handle)
            if root and cmds.objExists(root):
                self.lineEditRoot.setText(root)

    @undoable
    def createClusterCallback(self, lineEditHandle):
        """
        Callback to create a cluster on a transform
        :param QLineEdit lineEditHandle: the QLineEdit to store the handle name
        """
        result = None
        handle = lineEditHandle.text()
        if handle and cmds.objExists(handle) and cmds.objectType(handle, isAType='transform'):
            button = self.deformerTypeGrp.checkedButton()
            deformerType = button.text()
            typ = deformerType[0].lower() + deformerType[1:]
            if clusterLib.getClusterFromHandle(handle):
                MGlobal.displayWarning('[createClusterCallback] A cluster/softMod is already connected to node {0}'.format(handle))
            else:
                root = self.lineEditRoot.text()
                if not root:
                    result = clusterLib.createCluster(handle, typ)
                else:
                    result = clusterLib.createCluster(handle, typ, root)
                self.refreshMemberShip(handle)
        else:
            MGlobal.displayError('[createClusterCallback] Node {0} does not exist or has an invalid type, nodeType should be transform or a derivated type'.format(handle))

        return result

    def pickRootCallback(self, lineEditRoot):
        """
        Callback to store the root node
        :param QLineEdit lineEditRoot: the QLineEdit to store the root name
        """
        selection = cmds.ls(sl=True, tr=True) or []
        if selection:
            lineEditRoot.setText(selection[-1])

    @undoable
    def rootClusterCallback(self, lineEditHandle, lineEditRoot):
        """
        Callback to root/re-root a cluster
        :param QLineEdit lineEditHandle: the QLineEdit to store the handle name
        :param QLineEdit lineEditRoot: the QLineEdit to store the new root name
        """
        result = None
        handle = lineEditHandle.text()
        root = lineEditRoot.text()
        if (handle and cmds.objExists(handle) and cmds.objectType(handle, isAType='transform')):
            if (root and cmds.objExists(root) and cmds.objectType(root, isAType='transform')):
                if root != handle:
                    if clusterLib.isTweakedCluster(handle):
                        if not clusterLib.isClusterRooted(handle):
                            result = clusterLib.addClusterRoot(handle, root)
                        else:
                            currentRoot = clusterLib.getClusterRoot(handle)
                            if currentRoot and currentRoot == root:
                                MGlobal.displayWarning('[rootClusterCallback] The node {0} is already the root of cluster handle {1}'.format(root, handle))
                            else:
                                result = clusterLib.reRootCluster(handle, root)
                    else:
                        MGlobal.displayError('[rootClusterCallback] Handle {0} has not cluster connected or is not a tweaked cluster'.format(handle))
                else:
                    MGlobal.displayError('[rootClusterCallback] Handle {0} and root {1} are the same object'.format(handle, root))
            else:
                MGlobal.displayError('[rootClusterCallback] Root {0} does not exist or has an invalid type, nodeType should be transform or a derivated type'.format(root))
        else:
            MGlobal.displayError('[rootClusterCallback] Handle {0} does not exist or has an invalid type, nodeType should be transform or a derivated type'.format(handle))

        return result

    def refreshMemberShip(self, handle):
        """
        Refresh the membership listWidget
        :param handle: the cluster handle
        """
        self.listWidgetMemberShip.clear()
        self.labelDeformerType.setText('None:')
        self.lineEditCurrentCluster.setText('')
        self.labelMembersCount.setText('0 member')
        self.widgetTools.setEnabled(False)
        if cmds.objExists(handle):
            clusters = clusterLib.getClusterFromHandle(handle)
            if clusters:
                self.labelDeformerType.setText(cmds.nodeType(clusters[0]) + ':')
                self.lineEditCurrentCluster.setText(clusters[0])
                objectSet = clusterLib.getObjectSetFromHandle(handle)
                if cmds.objExists(objectSet):
                    members = cmds.sets(objectSet, query=True) or []
                    if members:
                        members = cmds.filterExpand(members, ex=True, sm=(31, 28, 36, 47, 46)) or []
                        buttonText = self.memberShipModeGrp.checkedButton().text()
                        if buttonText == 'Objects':
                            objects = []
                            for member in members:
                                node = attributeLib.nodeFromPlug(member)
                                if node not in objects:
                                    objects.append(node)

                            members = objects

                        self.addItemsToListWidget(self.listWidgetMemberShip, members, allowDuplicates=False)
                        count = len(members)
                        self.labelMembersCount.setText('{0} member(s)'.format(count))
                        self.widgetTools.setEnabled(True)

    @undoable
    def addComponentsCallback(self):
        """Add the current selected component to the current handle/cluster
        """
        handle = self.lineEditHandle.text()
        if handle:
            components = cmds.filterExpand(ex=True, sm=(31, 28, 36, 47, 46)) or []
            if not components:
                selection = cmds.ls(sl=True) or []
                if selection:
                    clusterLib.addShapesToCluster(handle, selection)
            else:
                clusterLib.addComponentToCluster(handle, components)

            self.refreshMemberShip(handle)

    def _itemsToComponents(self, items):
        """
        Convert the items selection in the listWidget to a Maya component selection
        :param list QListWidgetItem items: items
        :return Maya components list
        """
        components = []
        if items:
            for item in items:
                if isinstance(item, QListWidgetItem):
                    text = item.text()
                    components.append(text)

        return components

    @undoable
    def removeComponentsCallback(self):
        """
        Remove the listWidget selected components from the cluster memberShip
        """
        handle = self.lineEditHandle.text()
        if handle:
            items = self.listWidgetMemberShip.selectedItems()
            components = []
            if items:
                components = self._itemsToComponents(items)
            else:
                components = cmds.filterExpand(ex=True, sm=(31, 28, 36, 47, 46)) or []

            if components:
                clusterLib.removeComponentFromCluster(handle, components)
                self.refreshMemberShip(handle)

    def refreshMemberShipCallback(self):
        """
        Refresh the listWidget
        """
        handle = self.lineEditHandle.text()
        if handle:
            self.refreshMemberShip(handle)

    @undoable
    def pruneClusterCallback(self):
        """
        Prune the cluster
        """
        handle = self.lineEditHandle.text()
        if handle:
            try:
                clusterLib.pruneCluster(handle)
            except:
                pass
            self.refreshMemberShip(handle)

    @undoable
    def selectMembersCallback(self):
        """
        Select the members
        """
        items = self.listWidgetMemberShip.selectedItems()
        components = self._itemsToComponents(items)
        if components:
            cmds.select(components)

    def _objectsFromMembers(self, items):
        """
        Convert an item selection to a Maya objects selection
        :param QListWidgetItem list
        :rtyp: Maya objects list
        """
        objects = []
        components = self._itemsToComponents(items)
        if components:
            for component in components:
                node = attributeLib.nodeFromPlug(component)
                if node not in objects:
                    objects.append(node)

        return objects

    @undoable
    def selectObjectsCallback(self):
        """
        Select the object
        """
        items = self.listWidgetMemberShip.selectedItems()
        objects = self._objectsFromMembers(items)
        if objects:
            cmds.select(objects)

    def getSceneComponentSelectionCallback(self):
        """
        Get the component oin the scene and select the matching component in the memberShip list
        """
        components = cmds.filterExpand(ex=True, sm=(31, 28, 36, 47, 46)) or []
        if components:
            data = {}
            count = self.listWidgetMemberShip.count()
            for i in xrange(count):
                item = self.listWidgetMemberShip.item(i)
                item.setSelected(False)
                text = item.text()
                data[text] = item

            for component in components:
                if component in data:
                    item = data[component]
                    item.setSelected(True)

    def memberShipSelectionChangedCallback(self):
        """
        Callback called each time a selection is changed in the memberShip listWidget
        """
        if self.checkBoxAutoSelect.isChecked():
            self.selectMembersCallback()

    def toolButtonClickedCallback(self):
        """
        Called when a tool is clicked on the memberShip toolbar
        """
        button = self.toolGrp.checkedButton()
        if button:
            buttonName = self.toolGrp.checkedButton().objectName()
            if buttonName == 'pushButtonPaint':
                self.pushButtonEditMemberShip.setEnabled(False)
            elif buttonName == 'pushButtonEditMemberShip':
                self.pushButtonPaint.setEnabled(False)
        else:
            self.pushButtonEditMemberShip.setEnabled(True)
            self.pushButtonPaint.setEnabled(True)

    @undoable
    def autoSelectStateChangedCallback(self, state):
        """
        Callback called when the state of the auto select checkBox is changed
        :param boolean state: the state
        """
        if state:
            self.selectMembersCallback()

    @undoable
    def paintCallback(self):
        """
        Called when the paint cluster button is clicked/unclicked
        """
        cluster = self.lineEditCurrentCluster.text()
        isChecked = self.pushButtonPaint.isChecked()
        items = self.listWidgetMemberShip.selectedItems()
        objects = self._objectsFromMembers(items)
        if not objects:
            selection = cmds.ls(sl=True) or []
            if selection:
                shape = dagLib.getFirstShape(selection[-1])
                if dgLib.isDeformedBy(shape, cluster):
                    objects.append(shape)
                else:
                    self.pushButtonPaint.setChecked(False)
                    return
            else:
                self.pushButtonPaint.setChecked(False)
                return

        if isChecked and objects:
            infos = 'u: Paint operations\nn: Change value\nb: Change upper radius\nB: Change lower radius\n/: Pick value\nShift: Smooth\nAlt+f: Flood\nAlt+r: Toggle reflexion\nCtrl: inverse value'
            self.pushButtonPaint.setToolTip(infos)
            components = cmds.filterExpand(ex=True, sm=(31, 28, 36, 47, 46)) or []
            cmds.select(objects)
            typ = cmds.nodeType(cluster)
            if typ == 'cluster':
                mel.eval('artSetToolAndSelectAttr( "artAttrCtx", "cluster.' + cluster + '.weights" ); artAttrInitPaintableAttr;')
            elif typ == 'softMod':
                mel.eval('artSetToolAndSelectAttr( "artAttrCtx", "softMod.' + cluster + '.weights" ); artAttrInitPaintableAttr;')

            if components:
                cmds.select(components)

            # Create a callback that will capture artAttrCtx mel command
            #
            try:
                callbackId = MCommandMessage.addCommandCallback(self.trackClusterPaintToolCallback, self.uData)
                self.uData['ID'] = callbackId
                print "trackClusterPaintToolCallback callback created!"
            except Exception, err:
                print err

        else:
            components = cmds.filterExpand(ex=True, sm=(31, 28, 36, 47, 46)) or []
            self.pushButtonPaint.setToolTip('Paint weights for the selected shape/components')
            cmds.setToolTo('selectSuperContext')
            cmds.select(objects)
            if components:
                cmds.select(components)

    @undoable
    def editMemberShipCallback(self):
        """
        Called when the edit memberShip button is clicked/unclicked
        """
        cluster = self.lineEditCurrentCluster.text()
        isChecked = self.pushButtonEditMemberShip.isChecked()

        if not cmds.objExists(cluster):
            self.pushButtonEditMemberShip.setChecked(False)
            return

        if isChecked:
            infos = 'u: Shift add member\nCtrl: Remove member'
            self.pushButtonEditMemberShip.setToolTip(infos)
            cmds.select(cluster)

            mel.eval('setToolTo setEditContext;')
            # Create a callback that will capture artAttrCtx mel command
            #
            try:
                callbackId = MCommandMessage.addCommandCallback(self.trackEditMemberShipCallback, self.uData)
                self.uData['ID'] = callbackId
                print "trackClusterPaintToolCallback callback created!"
            except Exception, err:
                print err

        else:
            self.pushButtonEditMemberShip.setToolTip('Edit the membership of the selected cluster/softMod.')
            cmds.setToolTo('selectSuperContext')
            cmds.select(cluster)

    def trackEditMemberShipCallback(self, cmd, userData):
        """
        Track the mel commands executed by the edit memberShip tool
        """
        try:
            if cmds.currentCtx() == 'setEditContext':
                return
            else:  # the setEditContext has been left
                userData['paintButton'].setChecked(False)  # Unchecked the button and let the callbacks clean the tool
                userData['memberShipButton'].setEnabled(True)
                MMessage.removeCallback(userData['ID'])
                print 'Callback deleted!'
        except Exception, err:
            print err
            MMessage.removeCallback(userData['ID'])
            print 'Callback deleted!'

    def trackClusterPaintToolCallback(self, cmd, userData):
        """
        Track the mel commands executed by the paint cluster tool
        """
        try:
            if cmds.currentCtx() == 'artAttrContext':
                return
            else:  # the artAttrContext has been left
                userData['memberShipButton'].setChecked(False)  # Unchecked the button and let the callbacks clean the tool
                userData['paintButton'].setEnabled(True)
                MMessage.removeCallback(userData['ID'])
                print 'Callback deleted!'
        except Exception, err:
            print err
            MMessage.removeCallback(userData['ID'])
            print 'Callback deleted!'

    def memberShipModeCallback(self):
        """
        called when the radio button from the membership are changed
        """
        buttonText = self.memberShipModeGrp.checkedButton().text()
        if buttonText == 'Components':
            self.pushButtonRemoveComponent.setEnabled(True)
            self.pushButtonGetSceneComponentSel.setEnabled(True)
        else:
            self.pushButtonRemoveComponent.setEnabled(False)
            self.pushButtonGetSceneComponentSel.setEnabled(False)

        self.refreshMemberShipCallback()

    @undoable
    def cleanUpDeformerCallback(self):
        """
        Clean the differnt unused multi attrs indexes of the deformer
        """
        cluster = self.lineEditCurrentCluster.text()
        if dgLib.isDeformer(cluster):
            clusterLib.cleanUpDeformer(cluster, verbose=True)

    @undoable
    def fixGeomMatrixCallback(self):
        """
        The clusters have their matrix tweaked, the geomMatrix must be connected to avoid odd effects when the deformed object is grouped or its matrix is not identity
        """
        cluster = self.lineEditCurrentCluster.text()
        if dgLib.isDeformer(cluster):
            clusterLib.fixGeomMatrix(cluster, verbose=True)

    def launchWeightToolsCallback(self):
        """
        Launch the weight tools
        """
        weightsUI = weightsToolsUI.WeightsToolsUI()
        weightsUI.show()







