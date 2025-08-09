'''
Created on 17 mars 2015

@author: ogeorges
'''
from functools import partial
from os import path

#from PySide import QtCore
from uas.common.ui.qt_abstraction import Qt
from uas.common.ui.qt_abstraction import QTreeWidget, QTreeWidgetItem, QMenu, QCursor, \
    QAbstractItemView, QProgressBar, QIcon, QWidget, QLabel, \
    QComboBox, QLineEdit, QDoubleSpinBox, QCheckBox, QAction, QTabWidget, \
    QDialog

from maya import cmds
from maya.api.OpenMaya import MGlobal

import listControlGroupsUI
from core import control
from foundations import typeLib, guiLib, attributeLib
from foundations.decorators import undoable
from foundations.guiLib import QtUtils, Ressources

__refactor_date__ = 20180616
__refactor_author__ = "Juline"

class ControlGroupsTreeWidget(QTreeWidget, QtUtils):
    """Class to handle the controlGroups
    """
    def __init__(self, parent=None):
        '''
        '''
        QTreeWidget.__init__(self, parent)

        self.iconsPath = path.join(path.dirname(__file__), "icons")
        self.mouseBtn = None

        self.setSelectionMode(self.ExtendedSelection)
        self.setDragDropMode(self.InternalMove)
        self.setDragEnabled(True)
        self.setDropIndicatorShown(True)
        # ProgressBar
        #
        self.progressBar = None

        # Other custom treeWidgets
        #
        self.treeWidgetTemplates = None
        self.treeWidgetControls = None
        self.lineEditFilterCgByName = None
        # Add contextMenu treeWidgetControlGroups
        #
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.menuContextTreeWidgetControlGroups)

        # Refresh of the tree
        #
        self.refreshControlGroupsCallback()

        self.itemClicked.connect(self.cgItemClickedCallback)
        self.itemChanged.connect(self.cgItemChangedCallback)
        self.itemSelectionChanged.connect(partial(self.highlightParentCallback, self))
        self.itemExpanded.connect(self.keyExpandItemHierarchy)
        self.itemCollapsed.connect(self.keyCollapseItemHierarchy)

    def menuContextTreeWidgetControlGroups(self, point):
        '''
        '''
        treeWidgetItem = self.currentItem()
        treeWidgetItemsList = []
        selectionLength = 0
        treeWidget = None  # @UnusedVariable
        currentColumn = 0  # @UnusedVariable
        if isinstance(treeWidgetItem, QTreeWidgetItem):
            treeWidgetItemsList = self.selectedItems()
            selectionLength = len(treeWidgetItemsList)

            treeWidget = treeWidgetItem.treeWidget()  # @UnusedVariable
            currentColumn = self.currentColumn()  # @UnusedVariable

        # print selectionLength
        
        res = Ressources(self.iconsPath)

        cg = itemToControlGroup(treeWidgetItem)

        menu = QMenu(self)

        action = menu.addAction(res.icon('createCg'), "Create Cg")
        action.triggered.connect(self.createCgCallback)
        if selectionLength > 1:
            action.setEnabled(False)

        menu.addSeparator()

        action = menu.addAction(res.icon('refreshCg'), "Refresh")
        action.triggered.connect(self.refreshControlGroupsCallback)

        action = menu.addAction(res.icon('selectCg'), "Select cg")
        action.triggered.connect(self.selectCgCallback)
        if not selectionLength:
            action.setEnabled(False)

        action = menu.addAction(res.icon('renameCg'), "Rename Cg")
        action.triggered.connect(self.renameCgCallback)
        if not selectionLength:
            action.setEnabled(False)
        else:
            if selectionLength > 1 or cg.isCgASplit():
                action.setEnabled(False)

        menu.addSeparator()

        action = menu.addAction(res.icon('deleteCg'), "Delete Cg")
        action.triggered.connect(self.deleteCgCallback)
        if not selectionLength:
            action.setEnabled(False)
        else:
            if cg.isCgASplit():
                action.setEnabled(False)

        menu.addSeparator()

        action = menu.addAction(res.icon('parentCg'), "Parent Cg")
        action.triggered.connect(self.parentCgCallback)
        if selectionLength:
            if cg.isCgASplit():
                action.setEnabled(False)
        else:
            action.setEnabled(False)

        action = menu.addAction(res.icon('unparentCg'), "Unparent Cg")
        action.triggered.connect(self.unparentCgCallback)
        if selectionLength:
            if cg.isCgASplit():
                action.setEnabled(False)
        else:
            action.setEnabled(False)

        menu.addSeparator()

        action = menu.addAction(res.icon('addTemplate'), "Add nsTpl")
        action.triggered.connect(self.addTemplateCallback)
        if selectionLength:
            if selectionLength > 1 or cg.isCgASplit():
                action.setEnabled(False)
        else:
            action.setEnabled(False)

        action = menu.addAction(res.icon('buildCg'), "Build cg")
        action.triggered.connect(self.buildCgCallback)
        if selectionLength:
            if selectionLength > 1 or cg.isCgASplit():
                action.setEnabled(False)
        else:
            action.setEnabled(False)

        menu.addSeparator()

        action = menu.addAction(res.icon('addNodeAsControl'), "Add Node as Control")
        action.triggered.connect(self.addControlCallback)
        if not selectionLength or selectionLength > 1:
            action.setEnabled(False)

        menu.addSeparator()

        action = menu.addAction(res.icon('setBindPose'), "Set BindPose")
        action.triggered.connect(self.setBindPoseCgCallBack)
        if not selectionLength:
            action.setEnabled(False)

        action = menu.addAction(res.icon('goToBindPose'), "Go to BindPose")
        action.triggered.connect(self.goToBindPoseCgCallBack)
        if not selectionLength:
            action.setEnabled(False)

        action = menu.addAction(res.icon('resetBindPose'), "Reset BindPose")
        action.triggered.connect(self.resetBindPoseCgCallBack)
        if not selectionLength:
            action.setEnabled(False)

        menu.addSeparator()

        action = menu.addAction(res.icon('mirrorCgToRight'), "<< Mirror to Right")
        action.triggered.connect(partial(self.mirrorCgCallback, 'right', False))
        if selectionLength:
            if cg.isCgASplit():
                action.setEnabled(False)
        else:
            action.setEnabled(False)

        action = menu.addAction(res.icon('flipCg'), "Flip")
        action.triggered.connect(partial(self.mirrorCgCallback, 'right', True))
        if selectionLength:
            if cg.isCgASplit():
                action.setEnabled(False)
        else:
            action.setEnabled(False)

        action = menu.addAction(res.icon('mirrorCgToLeft'), "Mirror to Left >>")
        action.triggered.connect(partial(self.mirrorCgCallback, 'left', False))
        if selectionLength:
            if cg.isCgASplit():
                action.setEnabled(False)
        else:
            action.setEnabled(False)

        menu.exec_(QCursor.pos())

    def applyFilterCg(self):
        """Apply the filter after a refresh
        """
        if isinstance(self.lineEditFilterCgByName, QLineEdit):
            pattern = self.lineEditFilterCgByName.text()
            self.filterCgCallback(pattern)

    def filterCgCallback(self, pattern):
        """Allows to filter by name the cg group item
        :param str pattern: the shell style pattern to find
        :return: The filtered item or None
        :rtype: list or None
        """
        toShow = self.filterTreeWidget(self, pattern, verbose=False)

        if isinstance(self.treeWidgetTemplates, QTreeWidget):
            self.treeWidgetTemplates.clear()
        if isinstance(self.treeWidgetControls, QTreeWidget):
            self.treeWidgetControls.clear()

        return toShow

    def mousePressEvent(self, e):
        self.mouseBtn = e.buttons()
        return QTreeWidget.mousePressEvent(self, e)

    def mouseReleaseEvent(self, e):
        r = QTreeWidget.mouseReleaseEvent(self, e)
        self._mouseBtn = None
        return r

    @undoable
    def cgItemChangedCallback(self, *args, **kwargs):
        '''

        '''
        self.blockSignals(True)  # Block the signal to avoid looping by calling callbacks
        # print 'cgItemChanged: ', args, kwargs
        widgetItem = args[0]
        column = args[1]

        cg = itemToControlGroup(widgetItem)

        if column == 4 or column == 5:  # If the user wants to create/delete the ctrlSet
            checkState = False
            if widgetItem.checkState(column) == Qt.Checked:
                checkState = True
            node = cg.getControlGroup()
            try:
                if column == 4:
                    cmds.setAttr('{0}.doCtrlSet'.format(node), checkState)
                elif column == 5:
                    cmds.setAttr('{0}.doSkinSet'.format(node), checkState)

                cg.updateControlGroup()  # Force the refresh of the cg as well as the different objectSets

                res = Ressources(self.iconsPath)
                if checkState:
                    if column == 4:
                        widgetItem.setText(column, cg.getControlSet('ctrlSet'))
                    elif column == 5:
                        widgetItem.setText(column, cg.getControlSet('skinSet'))

                    widgetItem.setIcon(column, res.icon('objectSet'))
                else:
                    widgetItem.setText(column, '')
                    widgetItem.setIcon(column, QIcon())
            except:
                raise
                self.refreshCgItem(widgetItem)
        elif column == 6:  # If the user wants to split/unsplit the cg
            checkState = False
            if widgetItem.checkState(column) == Qt.Checked:
                checkState = True
            node = cg.getControlGroup()
            try:
                if cmds.attributeQuery('splitted', node=node, exists=True):
                    if checkState:
                        splits = cg.splitCg()
                        if splits:
                            for split in splits:
                                self.addCgItem(control.ControlGroup(split), widgetItem)
                            widgetItem.setExpanded(True)
                    else:
                        splits = cg.getSplits()
                        cg.unsplitCg()
                        if splits:
                            for split in splits:
                                self.removeCgItem(split, widgetItem)

                        widgetItem.setExpanded(False)
                        if widgetItem.childCount():
                            widgetItem.setExpanded(True)

                    self.refreshCgItem(widgetItem)
            except:
                raise

        self.blockSignals(False)  # restore the signals

    @undoable
    def cgItemClickedCallback(self, *args, **kwargs):
        '''
        '''
        # print 'cgItemClicked: ', args, kwargs
        if self.mouseBtn == Qt.MiddleButton:
            widgetItem = args[0]
            column = args[1]
            cg = itemToControlGroup(widgetItem)
            node = cg.getControlGroup()
            if cmds.objExists(node):
                    tabWidget = self.findFirstParentQtWidgetOfType(self.treeWidgetTemplates, QTabWidget)
                    currentIndex = tabWidget.currentIndex()
                    if column == 2:  # tpl group
                        cg.updateTemplates()  # To be sure that the controlGroup is up to date
                        if tabWidget:
                            if currentIndex == 1:
                                tabWidget.setCurrentIndex(0)  # Templates tree
                            else:
                                if self.treeWidgetTemplates:
                                    self.treeWidgetTemplates.clearSelection()
                                    self.treeWidgetTemplates.refreshTemplatesCallback()
                    elif column == 3:  # rig group
                        cg.updateMembers()
                        # if self.treeWidgetControls:
                        #    self.treeWidgetControls.refreshControlsCallback()
                        if tabWidget:
                            if currentIndex == 0:
                                tabWidget.setCurrentIndex(1)  # Controls tree
                            else:
                                if self.treeWidgetControls:
                                    self.treeWidgetControls.clearSelection()
                                    self.treeWidgetControls.refreshControlsCallback()
                    else:
                        if currentIndex == 0:
                            cg.updateTemplates()  # To be sure that the controlGroup is up to date
                            if self.treeWidgetTemplates:
                                self.treeWidgetTemplates.clearSelection()
                                self.treeWidgetTemplates.refreshTemplatesCallback()
                        elif currentIndex == 1:
                            cg.updateMembers()  # To be sure that the controlGroup is up to date
                            if self.treeWidgetControls:
                                self.treeWidgetControls.clearSelection()
                                self.treeWidgetControls.refreshControlsCallback()
            else:
                raise RuntimeError('[cgItemChangedCallback] The control group {0} does not exist anymore'.format(node))

    @undoable
    def selectCgCallback(self):
        """Select the control group nodes in the Maya scene
        :return: The selected cg
        :rtype: list
        :raises: RuntimeError unable to retreive the control group node
        :raises: RuntimeError the control group node does not exist anymore
        """
        selectedNodes = []
        selectedItems = self.selectedItems()
        if selectedItems:
            cmds.select(cl=True)
            for treeWidgetItem in selectedItems:
                try:
                    cgNode = itemToControlGroup(treeWidgetItem)
                    controlGroup = cgNode.getControlGroup()
                except:
                    raise RuntimeError('[selectCgCallback] Unable to retreive the control group node')

                if cmds.objExists(controlGroup):
                    cmds.select(controlGroup, add=True)
                    selectedNodes.append(controlGroup)
                else:
                    raise RuntimeError('[selectCgCallback] The control group node {0} does not exist anymore'.format(controlGroup))

        return selectedNodes

    @undoable
    def renameCgCallback(self):
        """Rename the control group node in the Maya scene
        :return: The selected cg
        :raises: RuntimeError unable to retreive the control group node
        """
        selectedItems = self.selectedItems()
        if len(selectedItems) == 1:
            treeWidgetItem = selectedItems[0]
            currentSelection = cmds.ls(sl=True) or []
            try:
                cgNode = itemToControlGroup(treeWidgetItem)
                cgNode.renameCg()
                self.refreshControlGroupsCallback()
            except:
                raise RuntimeError('[renameCgCallback] Unable to retreive the control group node')

            if currentSelection:
                cmds.select(currentSelection)

    def dropEvent(self, event):
        '''
        '''
        if event.source() == self:
            QAbstractItemView.dropEvent(self, event)

    def dropMimeData(self, parent, row, data, action):
        # print 'dropMimeData: ', parent, row, data, action
        if action == Qt.MoveAction:
            return self.moveCgSelection(parent, row)
        return False

    @undoable
    def moveCgSelection(self, parent, position):
        '''
        Si deplacement et non reparent, position represent le nouvel index de l'item
        '''
        # ======================================================================
        # print '- Drop Callback -'
        # if not parent:
        #     print 'parent: ', parent
        # else:
        #     print 'parent: ', parent.text(0)
        # print 'position: ', position
        # ======================================================================
        # save the selected items
        #
        selection = [QtCore.QPersistentModelIndex(i) for i in self.selectedIndexes()]
        # print 'selection: ', selection
        parent_index = self.indexFromItem(parent)
        if parent_index in selection:
            return False
        # save the drop location in case it gets moved
        #
        target = self.model().index(position, 0, parent_index).row()
        # print 'target: ', target
        if target < 0:
            target = position
        # remove the selected items
        #
        taken = []
        for index in reversed(selection):
            item = self.itemFromIndex(QtCore.QModelIndex(index))
            if item is None or item.parent() is None:
                taken.append(self.takeTopLevelItem(index.row()))
            else:
                taken.append(item.parent().takeChild(index.row()))

        # print 'taken: ', taken

        cgParent = None
        if parent is not None:
            cgParentName = parent.text(0)
            controlGroups = control.getNamedControlGroups(cgParentName)
            if controlGroups:
                cgParent = controlGroups[0]
            else:
                raise RuntimeError('Control group named {0} does not exist anymore, refresh the treeView'.format(cgParentName))

        for treeWidgetItem in taken:
            if treeWidgetItem is not None:
                cgName = treeWidgetItem.text(0)
                controlGroups = control.getNamedControlGroups(cgName)
                if controlGroups:
                    cg = controlGroups[0]
                    if cgParent:
                        cg.parentCgTo(cgParent)
                        parent.setExpanded(True)
                    else:
                        cg.unparentCg()
                    # print 'reparenting: ', treeWidgetItem.text(0)
                else:
                    raise RuntimeError('Control group named {0} does not exist anymore, refresh the treeView'.format(cgName))

        # insert the selected items at their new positions
        while taken:
            if position == -1:
                # append the items if position not specified
                #
                if parent_index.isValid():
                    parent.insertChild(parent.childCount(), taken.pop(0))
                else:
                    self.insertTopLevelItem(self.topLevelItemCount(), taken.pop(0))
            else:
                # insert the items at the specified position
                #
                if parent_index.isValid():
                    parent.insertChild(min(target, parent.childCount()), taken.pop(0))
                else:
                    self.insertTopLevelItem(min(target, self.topLevelItemCount()), taken.pop(0))

        for i in range(self.columnCount()):
            self.resizeColumnToContents(i)

        return True

    def refreshControlGroupsCallback(self):
        """Refresh the control groups treeWidget
        """
        self.blockSignals(True)  # Block the signal to avoid looping by calling callbacks

        states = self.storeTreeWidgetExpandAndSelectedState(self)
        self.clear()
        if isinstance(self.treeWidgetTemplates, QTreeWidget):
            self.treeWidgetTemplates .clear()
        if isinstance(self.treeWidgetControls, QTreeWidget):
            self.treeWidgetControls.clear()
        # self.setHeaderHidden(False)
        cgTopLevels = control.getSceneTopLevelControlGroups()
        data = {}
        for cgTopLevel in cgTopLevels:
            cgTopLevelItem = self.addCgItem(cgTopLevel, self)
            data[cgTopLevel.getControlGroup()] = cgTopLevelItem
            cgAllDescendants = cgTopLevel.listRelativesCg(ad=True)
            cgSorted = control.sortControlGroupsByHierarchyDepth(cgAllDescendants)
            if len(cgSorted):
                cgTopLevelItem.setExpanded(True)

                if isinstance(self.progressBar, QProgressBar):
                    self.progressBar.setMinimum(0)
                    self.progressBar.setMaximum(len(cgSorted))
                    self.progressBar.setVisible(True)

                count = 0
                for cg in cgSorted:
                    cgParents = cg.listRelativesCg(parent=True)
                    if cgParents:
                        parentGroup = cgParents[0].getControlGroup()
                        parentItem = data.get(parentGroup, self)
                        if parentItem:
                            cgItem = self.addCgItem(cg, parentItem)  # @UnusedVariable cgItem
                            data[cg.getControlGroup()] = cgItem
                            if isinstance(parentItem, QTreeWidgetItem):
                                parentItem.setExpanded(True)

                    count += 1
                    if isinstance(self.progressBar, QProgressBar):
                        self.progressBar.setValue(count)

                if isinstance(self.progressBar, QProgressBar):
                    self.progressBar.reset()
                    self.progressBar.setVisible(False)

        columnCount = self.columnCount()
        for i in range(columnCount):
            self.resizeColumnToContents(i)

        self.restoreTreeWidgetExpandAndSelectedState(self, states)
        self.applyFilterCg()
        self.blockSignals(False)

    def refreshCgItem(self, treeWidgetItem):
        '''
        Refresh a treeWidgetItem in the cg list
        if the item does not exist anymore, it will be suppress
        :param QTreeWidgetItem treeWidgetitem: The item to refresh
        :return: True if the item has been successfully refreshed, False if the controlGroup does not exist anymore
        :rtype: boolean
        '''
        if isinstance(treeWidgetItem, QTreeWidgetItem):
            treeWidget = treeWidgetItem.treeWidget()
            # cgName = treeWidgetItem.text(0)
            cg = itemToControlGroup(treeWidgetItem)
            if isinstance(cg, control.ControlGroup):
                treeWidget.blockSignals(True)  # Block the signal to avoid looping by calling callbacks
                res = Ressources(self.iconsPath)

                treeWidgetItem.setText(2, cg.getTplGroup())
                treeWidgetItem.setText(3, cg.getRigGroup())

                if cg.doCtrlSet is True:
                    ctrlSet = cg.getControlSet('ctrlSet')
                    treeWidgetItem.setText(4, ctrlSet)
                    treeWidgetItem.setCheckState(4, Qt.Checked)
                    cgIcon = res.icon('objectSet')
                    treeWidgetItem.setIcon(4, cgIcon)
                else:
                    treeWidgetItem.setText(4, '')
                    treeWidgetItem.setCheckState(4, Qt.Unchecked)
                    treeWidgetItem.setIcon(4, QIcon())

                if cg.doSkinSet is True:
                    skinSet = cg.getControlSet('skinSet')
                    treeWidgetItem.setText(5, skinSet)
                    treeWidgetItem.setCheckState(5, Qt.Checked)
                    cgIcon = res.icon('objectSet')
                    treeWidgetItem.setIcon(5, cgIcon)
                else:
                    treeWidgetItem.setText(5, '')
                    treeWidgetItem.setCheckState(5, Qt.Unchecked)
                    treeWidgetItem.setIcon(5, QIcon())

                if cmds.attributeQuery('splitted', node=cg.getControlGroup(), exists=True):
                    if cg.splitted is True:
                        treeWidgetItem.setText(6, 'L/R')
                        treeWidgetItem.setCheckState(6, Qt.Checked)
                        cgIcon = res.icon('splittedCgGroup')
                        treeWidgetItem.setIcon(6, cgIcon)
                    else:
                        treeWidgetItem.setText(6, '')
                        treeWidgetItem.setCheckState(6, Qt.Unchecked)
                        treeWidgetItem.setIcon(6, QIcon())

                treeWidgetItem.setExpanded(False)
                if treeWidgetItem.childCount():
                    treeWidgetItem.setExpanded(True)

                treeWidget.blockSignals(False)

    def addCgItem(self, cg, parent=None):
        """
        Add a cg item in the control groups QTreeWidget
        :param cg ControlGroup: the control group to add
        :param parent QTreeWidget or QTreeWidgetItem: the relative under which parent the new item
        :return: The new QTreeWidgetItem
        :rtype: QTreeWidgetItem
        """
        cgItem = None
        if typeLib.ObjectType(cg).isOfType('controlGroup'):
            if isinstance(parent, QTreeWidget) or isinstance(parent, QTreeWidgetItem):
                cgItem = QTreeWidgetItem(parent)
                cgItem.setText(0, cg.getControlGroup())

                res = Ressources(self.iconsPath)
                cgIcon = res.icon('cgGroup')
                cgItem.setIcon(0, cgIcon)

                cgItem.setText(1, cg.getControlGroupName())

                cgItem.setText(2, cg.getTplGroup())
                cgItem.setText(3, cg.getRigGroup())

                if cg.doCtrlSet is True:
                    cgItem.setCheckState(4, Qt.Checked)
                    cgItem.setText(4, cg.getControlSet('ctrlSet'))
                    cgIcon = res.icon('objectSet')
                    cgItem.setIcon(4, cgIcon)
                else:
                    cgItem.setCheckState(4, Qt.Unchecked)

                if cg.doSkinSet is True:
                    cgItem.setCheckState(5, Qt.Checked)
                    cgItem.setText(5, cg.getControlSet('skinSet'))
                    cgIcon = res.icon('objectSet')
                    cgItem.setIcon(5, cgIcon)
                else:
                    cgItem.setCheckState(5, Qt.Unchecked)

                if cmds.attributeQuery('splitted', node=cg.getControlGroup(), exists=True):
                    if cg.splitted is True:
                        cgItem.setCheckState(6, Qt.Checked)
                        cgItem.setText(6, 'L/R')
                        cgIcon = res.icon('splittedCgGroup')
                        cgItem.setIcon(6, cgIcon)
                    else:
                        cgItem.setCheckState(6, Qt.Unchecked)

                if cmds.attributeQuery('split', node=cg.getControlGroup(), exists=True):
                    cgItem.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsSelectable)

        # QApplication.processEvents()
        return cgItem

    def removeCgItem(self, controlGroup, parent=None):
        """
        Remove a cg item in the control groups QTreeWidget
        :param cg ControlGroup: the control group to remove
        :param parent QTreeWidget or QTreeWidgetItem: the relative under which the item is parented
        :return: The QTreeWidgetItem
        :rtype: QTreeWidgetItem
        """
        cgItem = None

        if isinstance(parent, QTreeWidget):
            topLevelItemCount = parent.topLevelItemCount()
            for index in xrange(topLevelItemCount):
                topLevelItem = parent.topLevelItem(index)
                text = topLevelItem.text(0)
                if text == controlGroup:
                    cgItem = parent.takeTopLevelItem(index)
                    break

        elif isinstance(parent, QTreeWidgetItem):
            childCount = parent.childCount()
            for index in xrange(childCount):
                item = parent.child(index)
                text = item.text(0)
                if text == controlGroup:
                    cgItem = parent.takeChild(index)
                    break

        return cgItem

    @undoable
    def createCgCallback(self):
        '''
        Callback to create a control group
        :param treeWidgetControlGroups QTreeWidget: the QTreeWidget under which the new item corresponding to the cg will be add
        :return: The created control group cg
        :rtype: ControlGroup
        :raises NameError: If the control group cg already exists
        '''
        cg = None
        result = cmds.promptDialog(title='Create Control Group', message='Enter Name: ', button=('OK', 'Cancel'), defaultButton='OK', cancelButton='Cancel', dismissString='Cancel')
        if result == 'OK':
            cgName = cmds.promptDialog(query=True, text=True)
            if len(cgName):
                if not cmds.objExists(cgName):
                    cg = control.ControlGroup(cgName, splittable=True, splitted=False)
                    self.addCgItem(cg, self)
                else:
                    raise NameError('[createCgCallback] The control group node {0} already exists'.format(cgName))

        return cg

    @undoable
    def deleteCgCallback(self):
        """Delete the selected controlGroups
        :param QTreeWidget treeWidgetControlGroups: The tree where the cg are listed
        :param QTreeWidget treeWidgetControls: The tree where the members of the cg are listed
        :param QTreeWidget treeWidgetTemplate: The tree where the templates of the cg are listed
        :rtype: [ControlGroup...]
        :raises RuntimeError: If one of the control groups does not exist anymore
        :raises RuntimeError: If one of the control groups is locked and can't be deleted
        """
        deletedControlGroups = []
        selectedItems = self.selectedItems()
        if len(selectedItems):
            result = cmds.confirmDialog(title='Delete Control Group(s)', icon='warning', message='The selected control groups will be deleted as well as their hierarchy', button=('OK', 'Selected Only', 'Cancel'), defaultButton='OK', cancelButton='Cancel', dismissString='Cancel')
            if result == 'OK' or result == 'Selected Only':
                if result == 'OK':
                    # No re-parenting, all the descendants will be deleted
                    #
                    for cgItem in selectedItems:

                        try:
                            cg = itemToControlGroup(cgItem)
                            controlGroup = cg.getControlGroup()
                        except:
                            continue

                        if controlGroup in deletedControlGroups:
                            continue
                        if cmds.objExists(controlGroup):
                            # handle all its descendants
                            #
                            cgAllDescendants = cg.listRelativesCg(ad=True) or []
                            cgAllDescendants.reverse()  # from tail to head
                            for cgDescendant in cgAllDescendants:
                                descendantControlGroup = cgDescendant.getControlGroup()
                                if cgDescendant.isCgASplit():
                                    cmds.confirmDialog(title='Delete Control group', icon='critical', message="The Control group {0} is a split cg and can't be deleted.\nUndo The operation, and unsplit the master control groups you want to delete".format(descendantControlGroup), button='OK', defaultButton='OK')
                                    return deletedControlGroups

                                if cmds.objExists(descendantControlGroup):
                                    cgDescendant.doCtrlSet = False
                                    cgDescendant.doSkinSet = False
                                    cgDescendant.updateControlGroupSet()  # Remove the control and skin sets
                                    try:
                                        cgDescendant.unparentCg()
                                        if cmds.lockNode(descendantControlGroup, query=True, lock=True):
                                            cmds.lockNode(descendantControlGroup, lock=False)
                                        cmds.delete(descendantControlGroup)
                                        print 'Delete: ', descendantControlGroup
                                        deletedControlGroups.append(descendantControlGroup)
                                    except:
                                        raise RuntimeError('[deleteCgCallback] Unable to delete descendant controlGroup {0}'.format(descendantControlGroup))

                            if cg.isCgASplit():
                                cmds.confirmDialog(title='Delete Control group', icon='critical', message="The Control group {0} is a split cg and can't be deleted.\nUndo The operation, and unsplit the master control groups you want to delete".format(controlGroup), button='OK', defaultButton='OK')
                                return deletedControlGroups
                            else:
                                cg.doCtrlSet = False
                                cg.doSkinSet = False
                                cg.updateControlGroupSet()  # Remove the control and skin sets
                                try:
                                    cg.unparentCg()
                                    if cmds.lockNode(controlGroup, query=True, lock=True):
                                        cmds.lockNode(controlGroup, lock=False)
                                    cmds.delete(controlGroup)
                                    # print 'Delete: ', controlGroup
                                    deletedControlGroups.append(controlGroup)
                                except:
                                    raise RuntimeError('[deleteCgCallback] Unable to delete controlGroup {0}'.format(controlGroup))
                        else:
                            raise RuntimeError('[deleteCgCallback] ControlGroup {0} does not exist anymore'.format(controlGroup))
                elif result == 'Selected Only':
                    # re-parenting, all unselected descendants
                    #
                    for cgItem in selectedItems:
                        allDescendantItems = self.listRelativesItems(cgItem, ad=True)
                        if allDescendantItems:
                            # List all the descendant items and search for the non selected ones
                            #
                            for descendantItem in allDescendantItems:
                                if not descendantItem.isSelected():
                                    cgDescendant = itemToControlGroup(descendantItem)
                                    allParentItems = self.listRelativesItems(descendantItem, ap=True)
                                    reparented = False
                                    for parentItem in allParentItems:
                                        if not parentItem.isSelected():
                                            cgParent = itemToControlGroup(parentItem)
                                            cgDescendant.parentCgTo(cgParent)
                                            reparented = True
                                            break
                                    if not reparented:
                                        cgDescendant.unparentCg()

                        try:
                            cg = itemToControlGroup(cgItem)
                            controlGroup = cg.getControlGroup()
                            cg.doCtrlSet = False
                            cg.doSkinSet = False
                            cg.updateControlGroupSet()  # Remove the control and skin sets
                            cg.unparentCg()
                            if cmds.lockNode(controlGroup, query=True, lock=True):
                                cmds.lockNode(controlGroup, lock=False)
                            cmds.delete(controlGroup)
                            print 'Delete: ', controlGroup
                            deletedControlGroups.append(controlGroup)
                        except:
                            raise RuntimeError('[deleteCgCallback] Unable to delete controlGroup {0}'.format(controlGroup))

                self.refreshControlGroupsCallback()

        return deletedControlGroups

    @undoable
    def parentCgCallback(self):
        """Parent the selected controlGroups to the last one selected
        :param QTreeWidget treeWidgetControlGroups: The tree where the cg are listed
        :param QTreeWidget treeWidgetControls: The tree where the members of the cg are listed
        :param QTreeWidget treeWidgetTemplate: The tree where the templates of the cg are listed
        :return: Success
        :rtype: Boolean
        :raises: RuntimeError if unable to retreive the parent control group
        :raises: RuntimeError if the future parent is be in the children's hierarchy
        """
        selectedItems = self.selectedItems()
        if len(selectedItems) >= 2:
            futureParentItem = selectedItems[-1]
            try:
                cgFutureParent = itemToControlGroup(futureParentItem)
            except:
                raise RuntimeError('[parentCgCallback] Unable to retreive the parent control group')
            childrenItems = selectedItems[:-1]
            # Tests to be sure that alle the potential children are not above the future parent
            #
            for childItem in childrenItems:
                allDescendantItems = self.listRelativesItems(childItem, ad=True)
                for descendantItem in allDescendantItems:
                    if descendantItem is futureParentItem:
                        raise RuntimeError("[parentCgCallback] The future parent can't be in the children's hierarchy")

            for childItem in childrenItems:
                try:
                    cg = itemToControlGroup(childItem)
                except:
                    raise RuntimeError('[parentCgCallback] Unable to retreive the child control group')

                cg.parentCgTo(cgFutureParent)

            self.refreshControlGroupsCallback()

    @undoable
    def unparentCgCallback(self):
        """Unparent the selected controlGroups
        :param QTreeWidget treeWidgetControlGroups: The tree where the cg are listed
        :param QTreeWidget treeWidgetControls: The tree where the members of the cg are listed
        :param QTreeWidget treeWidgetTemplate: The tree where the templates of the cg are listed
        :return: Success
        :rtype: Boolean
        :raises: RuntimeError if unable to retreive the parent control group
        :raises: RuntimeError if the future parent is be in the children's hierarchy
        """
        selectedItems = self.selectedItems()
        if len(selectedItems):
            for cgItem in selectedItems:
                try:
                    cg = itemToControlGroup(cgItem)
                except:
                    raise RuntimeError('[unparentCgCallback] Unable to retreive the child control group')

                cg.unparentCg()

            self.refreshControlGroupsCallback()

    @undoable
    def addTemplateCallback(self):
        """Add selected joints in the Maya scene as templates to the selected control group
        :return: The added templates or None
        :rtype: list or None
        :raises: RuntimeWarning A nsTpl can only be add to one control group
        :raises: RuntimeError if the control group does not exist anymore
        """
        addedNodes = []
        selectedItems = self.selectedItems()
        if len(selectedItems) == 1:
            selection = cmds.ls(sl=True, type='joint')
            if selection:
                cgItem = selectedItems[0]
                try:
                    cg = itemToControlGroup(cgItem)
                except:
                    raise RuntimeError('[addTemplateCallback] The control group does not exist anymore')

                templated = []
                for node in selection:
                    if typeLib.ObjectType(node).isOfType('controlTemplate'):
                        templated.append(node)
                    else:
                        cmds.warning('[addTemplateCallback] The node {0} was not templated, it has been automatically templated'.format(node))
                        control.ControlTemplate(node)
                        templated.append(node)

                addedNodes = cg.addTemplates(templated)

                tabWidget = self.findFirstParentQtWidgetOfType(self.treeWidgetTemplates, QTabWidget)
                if tabWidget:
                    tabWidget.setCurrentIndex(0)  # Templates tree

                self.treeWidgetTemplates.refreshTemplates(cg)
                self.refreshCgItem(cgItem)
        elif len(selectedItems) > 1:
            cmds.confirmDialog(title='Add Template', icon='warning', message='A nsTpl can only be add to one control group', button=('OK'), defaultButton='OK', cancelButton='Ok', dismissString='Ok')
            raise RuntimeWarning('[addTemplateCallback] A nsTpl can only be add to one control group')
        else:
            cmds.confirmDialog(title='Add Template', icon='warning', message='To add a nsTpl, select a control group', button=('OK'), defaultButton='OK', cancelButton='Ok', dismissString='Ok')
            raise RuntimeWarning('[addTemplateCallback] To add a nsTpl, select a control group')

        return addedNodes

    @undoable
    def buildCgCallback(self):
        """Build the fk rig for the selected controlGroup
        :return: The built fk
        :rtype: list or None
        :raises:
        """
        builtNodes = []
        selectedItems = self.selectedItems()
        if len(selectedItems) == 1:
            cgItem = selectedItems[0]
            try:
                cg = itemToControlGroup(cgItem)
            except:
                raise RuntimeError('[addTemplateCallback] The control group does not exist anymore')

            builtNodes = cg.buildControls(verbose=False, progressBar=self.progressBar)
            tabWidget = self.findFirstParentQtWidgetOfType(self.treeWidgetControls, QTabWidget)
            if tabWidget:
                tabWidget.setCurrentIndex(1)  # Controls tree

            self.treeWidgetControls.refreshControlsCallback()
            self.refreshCgItem(cgItem)
        else:
            cmds.confirmDialog(title='Build control group', icon='warning', message='Only one control group can be built at once', button=('OK'), defaultButton='OK', cancelButton='Ok', dismissString='Ok')
            raise RuntimeWarning('[buildCgCallback] Only one control group can be built at once')

        return builtNodes

    @undoable
    def addControlCallback(self):
        """Add selected dagNodes in the Maya scene as controls to the selected control group
        the necessary attributes are add to the node and it is connected to the Cg, but somme functionnalities are
        not available because there is no nsTpl for this control, this is used mainly for the facial rig, to save bindpose etc
        :return: The added controls or None
        :rtype: list or None
        :raises: RuntimeError if the control group does not exist anymore
        """
        addedNodes = []
        selectedItems = self.selectedItems()
        if len(selectedItems) == 1:
            cgItem = selectedItems[0]
            try:
                cg = itemToControlGroup(cgItem)
            except:
                raise RuntimeError('[addControlCallback] The control group does not exist anymore')

            selection = cmds.ls(sl=True, type='dagNode')
            if selection:
                for node in selection:
                    if not cg.isMemberOf(node, 'members'):
                        # print 'Add node ', node, ' as control'
                        ctrl = cg.addControl(node)
                        if ctrl:
                            addedNodes.append(ctrl)
                    else:
                        print 'Node ', node, ' is already a control connected to cg ', cg

                tabWidget = self.findFirstParentQtWidgetOfType(self.treeWidgetControls, QTabWidget)
                if tabWidget:
                    tabWidget.setCurrentIndex(1)  # Controls tree

                self.treeWidgetControls.refreshControlsCallback()
                self.refreshCgItem(cgItem)
        else:
            cmds.confirmDialog(title='Add Controls', icon='warning', message='A control can only be add to one control group', button=('OK'), defaultButton='OK', cancelButton='Ok', dismissString='Ok')
            raise RuntimeWarning('[addControlCallback] A control can only be add to one control group')

        return addedNodes

    @undoable
    def setBindPoseCgCallBack(self):
        """Set the bindPose of the selected control groups
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            for item in selectedItems:
                cg = itemToControlGroup(item)
                cg.setBindPoseCg(progressBar=self.progressBar)

    @undoable
    def goToBindPoseCgCallBack(self):
        """Go to the saved bindPose of the selected control groups
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            for item in selectedItems:
                cg = itemToControlGroup(item)
                cg.goToBindPoseCg(progressBar=self.progressBar)

    @undoable
    def resetBindPoseCgCallBack(self):
        """Reset the bindPose of the selected control groups to the default values of the attributes
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            for item in selectedItems:
                cg = itemToControlGroup(item)
                cg.resetBindPoseCg(progressBar=self.progressBar)

    @undoable
    def mirrorCgCallback(self, direction, flip):
        """Callback to mirror a cg
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            for item in selectedItems:
                cg = itemToControlGroup(item)
                cg.mirrorPoseCg(restorePose=False, direction=direction, flip=flip, progressBar=self.progressBar, verbose=False)


class TemplatesTreeWidget(QTreeWidget, QtUtils):
    """Class to handle the templates
    """
    def __init__(self, parent=None):
        """
        """
        QTreeWidget.__init__(self, parent)

        self.iconsPath = path.join(path.dirname(__file__), "icons")

        self.setDragDropMode(self.InternalMove)
        self.setDragEnabled(True)
        self.setDropIndicatorShown(True)

        self.progressBar = None
        self.treeWidgetControlGroups = None
        self.templateSettings = None
        self.comboBoxLocation = None
        self.checkBoxIsMirrored = None
        if isinstance(self.checkBoxIsMirrored, QCheckBox):
            self.checkBoxIsMirrored.setDisabled(True)
            self.checkBoxIsMirrored.setChecked(False)

        self.lineEditFilterTemplateByName = None
        self.interactiveSelectFunction = None
        # Add contextMenu treeWidgetTemplates
        #
        self.interactiveSelection = None

        self.removeTemplateMenu = QMenu(self)
        self.removeTemplateSubMenu = None

        self.parentTemplateMenu = QMenu(self)
        self.parentTemplateSubMenu = None

        self.unparentTemplateMenu = QMenu(self)
        self.unparentTemplateSubMenu = None

        self.interactiveSelection = QAction(self)
        self.interactiveSelection.setObjectName('interactiveSelectionAction')
        self.interactiveSelection.setText('Interactive Selection')
        self.interactiveSelection.setCheckable(True)
        self.interactiveSelection.triggered.connect(partial(self.saveActionCheckState, self.interactiveSelection))
        self.restoreActionCheckState(self.interactiveSelection, default=False)

        self.actionBelow = QAction(self)
        self.actionBelow.setObjectName('tplRemoveTemplateBelow')
        self.actionBelow.setText('Remove nsTpl(s) in the hierarchy below')
        self.actionBelow.setCheckable(True)
        self.restoreActionCheckState(self.actionBelow, default=True)
        self.actionBelow.triggered.connect(partial(self.saveActionCheckState, self.actionBelow))
        self.removeTemplateMenu.addAction(self.actionBelow)

        self.actionDeleteMembers = QAction(self)
        self.actionDeleteMembers.setObjectName('tplDeleteMembers')
        self.actionDeleteMembers.setText('Delete Member(s)')
        self.actionDeleteMembers.setCheckable(True)
        self.restoreActionCheckState(self.actionDeleteMembers, default=True)
        self.actionDeleteMembers.triggered.connect(partial(self.saveActionCheckState, self.actionDeleteMembers))
        self.actionDeleteMembers.triggered.connect(self.deleteMembersCallback)
        self.removeTemplateMenu.addAction(self.actionDeleteMembers)

        self.actionRemoveMembers = QAction(self)
        self.actionRemoveMembers.setObjectName('tplRemoveMembers')
        self.actionRemoveMembers.setText('Remove Member(s)')
        self.actionRemoveMembers.setCheckable(True)
        self.restoreActionCheckState(self.actionRemoveMembers, default=True)
        self.actionRemoveMembers.triggered.connect(partial(self.saveActionCheckState, self.actionRemoveMembers))
        self.removeTemplateMenu.addAction(self.actionRemoveMembers)

        self.deleteMembersCallback()

        self.actionParentBelow = QAction('Apply Below', self)
        self.actionParentBelow.setObjectName('tplReparentBelow')
        self.actionParentBelow.setCheckable(True)
        self.restoreActionCheckState(self.actionParentBelow, default=True)
        self.actionParentBelow.triggered.connect(partial(self.saveActionCheckState, self.actionParentBelow))
        self.parentTemplateMenu.addAction(self.actionParentBelow)
        self.unparentTemplateMenu.addAction(self.actionParentBelow)

        self.actionApplyOnMember = QAction('Apply On Member', self)
        self.actionApplyOnMember.setObjectName('tplApplyOnMember')
        self.actionApplyOnMember.setCheckable(True)
        self.restoreActionCheckState(self.actionApplyOnMember, default=True)
        self.actionApplyOnMember.triggered.connect(partial(self.saveActionCheckState, self.actionApplyOnMember))
        self.parentTemplateMenu.addAction(self.actionApplyOnMember)
        self.unparentTemplateMenu.addAction(self.actionApplyOnMember)

        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.menuContextTreeWidgetTemplates)

        # add callback
        #
        self.itemClicked.connect(self.tplItemClickedCallback)
        self.itemSelectionChanged.connect(self.tplItemSelectionChangedCallback)
        self.itemSelectionChanged.connect(partial(self.highlightParentCallback, self))
        self.itemExpanded.connect(self.keyExpandItemHierarchy)
        self.itemCollapsed.connect(self.keyCollapseItemHierarchy)

    def deleteMembersCallback(self, *args, **kwargs):
        """callback to force the removing of a member if this member is deleted
        """
        # print 'deleteMembersCallback', args, kwargs
        if self.actionDeleteMembers.isChecked():
            self.actionRemoveMembers.blockSignals(True)
            self.actionRemoveMembers.setChecked(True)
            self.actionRemoveMembers.setEnabled(False)
            self.actionRemoveMembers.blockSignals(False)
        else:
            self.actionRemoveMembers.setEnabled(True)
            self.restoreActionCheckState(self.actionRemoveMembers, default=True)

    def menuContextTreeWidgetTemplates(self, point):
        '''
        '''
        treeWidgetItem = self.currentItem()
        treeWidgetItemsList = []
        selectionLength = 0  # @UnusedVariable
        treeWidget = None  # @UnusedVariable
        currentColumn = 0  # @UnusedVariable
        if isinstance(treeWidgetItem, QTreeWidgetItem):
            treeWidgetItemsList = self.selectedItems()
            selectionLength = len(treeWidgetItemsList)  # @UnusedVariable

            treeWidget = treeWidgetItem.treeWidget()  # @UnusedVariable
            currentColumn = self.currentColumn()  # @UnusedVariable

        mainMenu = QMenu(self)
        action = mainMenu.addAction("Refresh")
        action.triggered.connect(self.refreshTemplatesCallback)

        selectSubMenu = mainMenu.addMenu('Selection')
        selectAction = selectSubMenu.addAction("Select Node(s)")
        selectAction.triggered.connect(self.selectTemplateCallback)

        if callable(self.interactiveSelectFunction):
            self.interactiveSelection.triggered.connect(self.interactiveSelectFunction)
            selectSubMenu.addAction(self.interactiveSelection)

        mainMenu.addSeparator()

        self.removeTemplateSubMenu = guiLib.Submenu('Remove Template(s)', mainMenu, self.removeTemplateCallback)  # allows the user to directly click on the menu
        mainMenu.addMenu(self.removeTemplateSubMenu)

        self.removeTemplateSubMenu.addAction(self.actionBelow)
        self.removeTemplateSubMenu.addAction(self.actionRemoveMembers)
        self.removeTemplateSubMenu.addAction(self.actionDeleteMembers)

        mainMenu.addSeparator()

        self.parentTemplateSubMenu = guiLib.Submenu('Parent Template(s)', mainMenu, self.parentTemplateCallback)  # allows the user to directly click on the menu
        mainMenu.addMenu(self.parentTemplateSubMenu)

        self.parentTemplateSubMenu.addAction(self.actionParentBelow)
        self.parentTemplateSubMenu.addAction(self.actionApplyOnMember)

        self.unparentTemplateSubMenu = guiLib.Submenu('Unparent Template(s)', mainMenu, self.unparentTemplateCallback)  # allows the user to directly click on the menu
        mainMenu.addMenu(self.unparentTemplateSubMenu)

        self.unparentTemplateSubMenu.addAction(self.actionParentBelow)
        self.unparentTemplateSubMenu.addAction(self.actionApplyOnMember)

        mainMenu.addSeparator()

        action = mainMenu.addAction("Move templates to Cg")
        action.triggered.connect(self.moveTemplatesToCgCallback)
        if selectionLength != 1:
            action.setEnabled(False)

        mainMenu.exec_(QCursor.pos())

    @undoable
    def moveTemplatesToCgCallback(self):
        """
        Move the selected templates and the corresponding controls to the cg
        :TODO: reconnect membership visibility of the members
        """
        treeWidgetItemsList = self.selectedItems()
        if len(treeWidgetItemsList) == 1:
            templateNode = self.selectedItems()[0].text(0)

            templateObject = control.ControlTemplate(templateNode)
            listCg = listControlGroupsUI.ListControlGroupsUI().exec_()
            if listCg[1] == QDialog.Accepted:
                toCgNode = listCg[0][0]
                toCgObject = control.ControlGroup(toCgNode)
                tplGroup = toCgObject.getTplGroup()
                rigGroup = toCgObject.getRigGroup()
                if not cmds.objExists(tplGroup):
                    MGlobal.displayWarning('[moveTemplatesToCgCallback] Tpl group does not exist')
                    tplGroup = toCgObject.createTplGroup()

                templateObject.unparentTemplate(below=True)
                templateNode = templateObject.getControlTemplate()
                templateNode = cmds.parent(templateNode, tplGroup)[0]
                controlNodes = templateObject.getControls(location='all')
                if controlNodes:
                    for controlNode in controlNodes:
                        controlObject = control.Control(controlNode)
                        controlObject.unparentControl(below=True)
                        rootNode = controlObject.getNode('root')
                        if not cmds.objExists(rigGroup):
                            MGlobal.displayWarning('[moveTemplatesToCgCallback] Rig group does not exist anymore')
                            rigGroup = toCgObject.createRigGroup()

                        rootNode = cmds.parent(rootNode, rigGroup)[0]

                templateObjects = templateObject.listRelativesTemplate(ad=True)
                templateObjects.insert(0, templateObject)
                for templateObject in templateObjects:
                    templateNode = templateObject.getControlTemplate()
                    print 'templateNode:', templateNode
                    outMessagePlugs = cmds.connectionInfo('{0}.message'.format(templateNode), dfs=True) or []
                    if outMessagePlugs:
                        for outMessagePlug in outMessagePlugs:
                            outMessageAttr = attributeLib.baseAttributeName(outMessagePlug)
                            if outMessageAttr == 'templates':
                                outMessageNode = attributeLib.nodeFromPlug(outMessagePlug)
                                if typeLib.ObjectType(outMessageNode).isOfType('controlGroup'):
                                    print ' -> cgGroup', outMessagePlug
                                    cmds.disconnectAttr('{0}.message'.format(templateNode), outMessagePlug)
                                    idx = attributeLib.attributeIndexFromPlug(outMessagePlug, 'templates')
                                    cmds.removeMultiInstance(outMessagePlug, b=True)
                                    idx = attributeLib.getMultiFirstAvailableIndex(toCgNode, 'templates')
                                    destPlug = '{0}.templates[{1}]'.format(toCgNode, idx)
                                    cmds.connectAttr('{0}.message'.format(templateNode), destPlug)
                                    print ' -> cgGroup', destPlug
                                    break
                    # Handle the controls created
                    #
                    controlNodes = templateObject.getControls(location='all')
                    if controlNodes:
                        for controlNode in controlNodes:
                            outMessagePlugs = cmds.connectionInfo('{0}.message'.format(controlNode), dfs=True) or []
                            if outMessagePlugs:
                                for outMessagePlug in outMessagePlugs:
                                    outMessageAttr = attributeLib.baseAttributeName(outMessagePlug)
                                    if outMessageAttr == 'members':
                                        outMessageNode = attributeLib.nodeFromPlug(outMessagePlug)
                                        if typeLib.ObjectType(outMessageNode).isOfType('controlGroup'):
                                            cmds.disconnectAttr('{0}.message'.format(controlNode), outMessagePlug)
                                            idx = attributeLib.attributeIndexFromPlug(outMessagePlug, 'members')
                                            cmds.removeMultiInstance(outMessagePlug, b=True)
                                            idx = attributeLib.getMultiFirstAvailableIndex(toCgNode, 'members')
                                            cmds.connectAttr('{0}.message'.format(controlNode), '{0}.members[{1}]'.format(toCgNode, idx))
                                            break

                self.refreshTemplatesCallback()

    def applyFilterTemplates(self):
        """Apply the filter after a refresh
        """
        if isinstance(self.lineEditFilterTemplateByName, QLineEdit):
            pattern = self.lineEditFilterTemplateByName.text()
            self.filterTemplatesCallback(pattern)

    def filterTemplatesCallback(self, pattern):
        """Allows to filter by name the control templates item
        :param str pattern: the shell style pattern to find
        :return: The filtered item or None
        :rtype: list or None
        """
        toShow = self.filterTreeWidget(self, pattern, verbose=False)
        return toShow

    def dropEvent(self, event):
        '''
        '''
        if event.source() == self:
            QAbstractItemView.dropEvent(self, event)

    def dropMimeData(self, parent, row, data, action):
        # print 'dropMimeData: ', parent, row, data, action
        if action == Qt.MoveAction:
            return self.moveTemplateSelection(parent, row)
        return False

    @undoable
    def moveTemplateSelection(self, parent, position):
        '''
        Si deplacement et non reparent, position represent le nouvel index de l'item
        '''
        selection = [QtCore.QPersistentModelIndex(i) for i in self.selectedIndexes()]
        # print 'selection: ', selection
        parent_index = self.indexFromItem(parent)
        if parent_index in selection:
            return False
        # save the drop location in case it gets moved
        #
        target = self.model().index(position, 0, parent_index).row()
        # print 'target: ', target
        if target < 0:
            target = position
        # remove the selected items
        #
        taken = []
        for index in reversed(selection):
            item = self.itemFromIndex(QtCore.QModelIndex(index))
            if item is None or item.parent() is None:
                taken.append(self.takeTopLevelItem(index.row()))
            else:
                taken.append(item.parent().takeChild(index.row()))

        # print 'taken: ', taken

        tplTemplateParent = None
        if parent is not None:
            templateParentName = parent.text(0)
            try:
                tplTemplateParent = control.ControlTemplate(templateParentName)
            except:
                raise RuntimeError('Control named {0} does not exist anymore, refresh the treeView'.format(templateParentName))

        for treeWidgetItem in taken:
            if treeWidgetItem is not None:
                templateName = treeWidgetItem.text(0)
                try:
                    tplTemplate = control.ControlTemplate(templateName)
                    controls = tplTemplate.getControls(location='all')
                    if tplTemplateParent:
                        tplTemplate.parentTemplateTo(tplTemplateParent, below=True)
                        # Add code to handle the drag result on the members
                        #
                        if self.actionApplyOnMember.isChecked() and controls:
                            for ctrl in controls:
                                c = control.Control(ctrl)
                                loc = c.getControlLocation()
                                controlParents = tplTemplateParent.getControls(location=loc)
                                if not controlParents:  # Unable to find a parent with the same location, perhaps the parent is branch root on the middle
                                    controlParents = tplTemplateParent.getControls(location='middle')
                                if controlParents:
                                    controlParent = controlParents[0]
                                    if cmds.objExists(controlParent):
                                        cParent = control.Control(controlParent)
                                        if not cParent.isControlParentOf(c):
                                            c.parentControlTo(cParent, below=True)
                    else:
                        tplTemplate.unparentTemplate(below=True)
                        # Add code to handle the drag result on the members
                        #
                        if self.actionApplyOnMember.isChecked() and controls:
                            for ctrl in controls:
                                c = control.Control(ctrl)
                                c.unparentControl(below=True)

                    if parent is not None:
                        parent.setExpanded(True)

                    # print 'reparenting: ', treeWidgetItem.text(0)
                except:
                    raise RuntimeError('Problem during reparenting of control nsTpl named {0}'.format(templateName))

        # insert the selected items at their new positions
        while taken:
            if position == -1:
                # append the items if position not specified
                #
                if parent_index.isValid():
                    parent.insertChild(parent.childCount(), taken.pop(0))
                else:
                    self.insertTopLevelItem(self.topLevelItemCount(), taken.pop(0))
            else:
                # insert the items at the specified position
                #
                if parent_index.isValid():
                    parent.insertChild(min(target, parent.childCount()), taken.pop(0))
                else:
                    self.insertTopLevelItem(min(target, self.topLevelItemCount()), taken.pop(0))

        for i in range(self.columnCount()):
            self.resizeColumnToContents(i)

        return True

    def tplItemClickedCallback(self, *args, **kwargs):
        '''
        '''
        # print 'tplItemClicked: ', args, kwargs
        widgetItem = args[0]
        column = args[1]  # @UnusedVariable
        tplNode = widgetItem.text(0)
        if cmds.objExists(tplNode):
            self.refreshTemplateSettings(tplNode)
            self.locationChangedCallback(self.comboBoxLocation.currentIndex())
        else:
            raise RuntimeError('[tplItemClickedCallback] The nsTpl {0} does not exist anymore'.format(tplNode))

    def tplItemSelectionChangedCallback(self, *args, **kwargs):
        """Callback called each time the selection is changed in the nsTpl treeWidget
        """
        # print 'tplItemSelectionChangedCallback: ', args, kwargs
        selectedItems = self.selectedItems()
        if selectedItems:
            tplNode = selectedItems[-1].text(0)
            if cmds.objExists(tplNode):
                self.refreshTemplateSettings(tplNode)
                self.locationChangedCallback(self.comboBoxLocation.currentIndex())
            else:
                raise RuntimeError('[tplItemClickedCallback] The nsTpl {0} does not exist anymore'.format(tplNode))

            if isinstance(self.interactiveSelection, QAction):
                if self.interactiveSelection.isChecked():
                    self.interactiveSelectFunction()

    def settingWidgetToAttributeName(self, widget):
        """From the name of a widget, build the maya attribute name
        :param QWidget widget: The widget to analyze
        :return: attribute name
        :rtype: str
        """
        attribute = ''
        if isinstance(widget, QWidget):
            widgetName = widget.objectName()
            classType = widget.__class__.__name__  # retreive as a string the class name of the widget
            classString = classType[1:][:1].lower() + classType[2:]  # remove the Q and the Maj
            attributeCapitalized = (widgetName.replace(classString, ''))
            attribute = attributeCapitalized[:1].lower() + attributeCapitalized[1:]

        return attribute

    def refreshTemplateSettings(self, tplNode=None):
        """Refresh the settings editor of the selected nsTpl nodes
        :param QGroupBox templateSettings: groupBox where all the widgets are stored
        :param Maya joint: the nsTpl node
        """
        if self.templateSettings and cmds.objExists(tplNode):
            layout = self.templateSettings.layout()
            count = layout.count()
            for idx in range(count):
                widget = layout.itemAt(idx).widget()
                if not isinstance(widget, QLabel):
                    # classType = widget.__class__.__name__
                    attribute = self.settingWidgetToAttributeName(widget)
                    if cmds.attributeQuery(attribute, node=tplNode, exists=True):
                        widget.blockSignals(True)
                        plug = tplNode + '.' + attribute
                        if isinstance(widget, QComboBox):
                            value = cmds.getAttr(plug)
                            widget.setCurrentIndex(value)
                        elif isinstance(widget, QLineEdit):
                            value = cmds.getAttr(plug)
                            widget.setText(value)
                        elif isinstance(widget, QDoubleSpinBox):
                            value = cmds.getAttr(plug)
                            widget.setValue(value)
                        elif isinstance(widget, QCheckBox):
                            value = cmds.getAttr(plug)
                            widget.setChecked(value)

                        widget.blockSignals(False)
                        # print attribute, value, classType

    def locationChangedCallback(self, *args):
        """
        Based on the choosen location, lock and disable the mirroring option
        :param widget: The widget to lock
        """
        currentLocation = self.comboBoxLocation.currentText()
        if currentLocation != 'left' and currentLocation != 'right':
            self.checkBoxIsMirrored.setChecked(False)
            self.checkBoxIsMirrored.setDisabled(True)
        else:
            self.checkBoxIsMirrored.setDisabled(False)

        self.setSettingCallback(widget=self.checkBoxIsMirrored)

    @undoable
    def setSettingCallback(self, widget=None, *args):
        """This function is a generic callback to set the current value back on the selected node in the Maya scene
        :param QWidget widget: The widget to read the value from, could be for the moment: QComboBox, QCheckBox, QLineEdit, QDoubleSpinBox
        :return: Success if the setAttr is successfull
        :rtype: Boolean
        """
        success = True
        # print 'setSettingCallback: ', widget, self, args
        itemSelectionList = self.selectedItems()
        if itemSelectionList:
            if isinstance(widget, (QComboBox, QCheckBox, QLineEdit, QDoubleSpinBox)):
                for treeWidgetItem in itemSelectionList:
                    tplNode = treeWidgetItem.text(0)
                    attribute = self.settingWidgetToAttributeName(widget)
                    plug = tplNode + '.' + attribute
                    try:
                        if isinstance(widget, QComboBox):
                            value = widget.currentIndex()
                            cmds.setAttr(plug, value)
                        elif isinstance(widget, QLineEdit):
                            value = widget.text()
                            cmds.setAttr(plug, value, type='string')
                        elif isinstance(widget, QDoubleSpinBox):
                            value = widget.value()
                            cmds.setAttr(plug, value)
                        elif isinstance(widget, QCheckBox):
                            value = widget.isChecked()
                            cmds.setAttr(plug, value)
                        # print 'Set plug: ', plug, value
                    except:
                        success = False
                        continue
        return success

    @undoable
    def refreshTemplatesCallback(self):
        """Callback to refresh the templates treeWidget
        """
        if isinstance(self.treeWidgetControlGroups, QTreeWidget):
            selectedItems = self.treeWidgetControlGroups.selectedItems()
            if selectedItems:
                cgItem = selectedItems[-1]
                cg = itemToControlGroup(cgItem)
                if isinstance(cg, control.ControlGroup):
                    self.refreshTemplates(cg)
                    self.applyFilterTemplates()

    def refreshTemplates(self, cg=None):
        """Refresh the templates QTreeWidget
        :param ControlGroup cg: the control group to read the templates from
        """
        if isinstance(cg, control.ControlGroup):
            states = self.storeTreeWidgetExpandAndSelectedState(self)
            self.clear()
            tplGroup = cg.getTplGroup()
            if cmds.objExists(tplGroup):
                # prepare the icon
                #
                res = Ressources(self.iconsPath)
                tplIcon = res.icon('nsTpl')
                # get the nsTpl of the cg
                #
                templateNodes = cg.getTemplates()  # retreive a list of Maya dagNodes tagged as templates
                # list verything in the nsTpl group
                #
                templateNodeTopLevels = cmds.listRelatives(tplGroup, pa=True, c=True) or []  # everything under the nsTpl group
                data = {}
                for templateNodeTopLevel in templateNodeTopLevels:
                    tplTopLevelItem = None
                    if templateNodeTopLevel in templateNodes:
                        tplTopLevelItem = QTreeWidgetItem(self)
                        tplTopLevelItem.setText(0, templateNodeTopLevel)
                        tplTopLevelItem.setIcon(0, tplIcon)
                        data[templateNodeTopLevel] = tplTopLevelItem

                        templateNodesBranch = cmds.listRelatives(templateNodeTopLevel, pa=True, ad=True) or []
                        if templateNodesBranch:
                            templateNodesBranch.reverse()
                            tplTopLevelItem.setExpanded(True)
                            previousNodeItem = tplTopLevelItem

                            if isinstance(self.progressBar, QProgressBar):
                                self.progressBar.setMinimum(0)
                                self.progressBar.setMaximum(len(templateNodesBranch))
                                self.progressBar.setVisible(True)

                            count = 0
                            for templateNode in templateNodesBranch:
                                if templateNode in templateNodes:
                                    # search for the parent item based on the Maya scene tree
                                    #
                                    tpl = control.ControlTemplate(templateNode)
                                    tplAllParents = tpl.listRelativesTemplate(ap=True)
                                    previousNodeItem = self  # in case of problem
                                    for tplParent in tplAllParents:
                                        controlTemplate = tplParent.getControlTemplate()
                                        previousNodeItem = data.get(controlTemplate)
                                        if previousNodeItem:
                                            break
                                    tplNodeItem = QTreeWidgetItem(previousNodeItem)
                                    tplNodeItem.setText(0, templateNode)
                                    tplNodeItem.setIcon(0, tplIcon)
                                    tplNodeItem.setExpanded(True)
                                    data[templateNode] = tplNodeItem

                                count += 1
                                if isinstance(self.progressBar, QProgressBar):
                                    self.progressBar.setValue(count)

                            if isinstance(self.progressBar, QProgressBar):
                                self.progressBar.reset()
                                self.progressBar.setVisible(False)

            self.restoreTreeWidgetExpandAndSelectedState(self, states)

    @undoable
    def removeTemplateCallback(self):
        """Allows to remove a nsTpl from a controlGroup
        :return: The removed templates
        :rtype: list
        :raises: RuntimeError unable to find the controlGroup for the nsTpl node
        :raises: RuntimeError the nsTpl node does not exist anymore
        :raises: RuntimeError unable to remove the nsTpl
        """
        removedTemplates = []
        selectedItems = self.selectedItems()
        if selectedItems:
            cg = None
            for treeWidgetItem in selectedItems:
                tplNode = treeWidgetItem.text(0)
                if cmds.objExists(tplNode):
                    tpl = control.ControlTemplate(tplNode)
                    cg = tpl.getControlGroup()
                    if cg:
                        try:
                            below = self.actionBelow.isChecked()
                            removeMember = self.actionRemoveMembers.isChecked()
                            deleteMember = self.actionDeleteMembers.isChecked()
                            cg.removeTemplate(tplNode, below, removeMember, deleteMember, progressBar=self.progressBar)
                            removedTemplates.append(tplNode)
                        except:
                            raise RuntimeError('[removeTemplateCallback] Unable to remove nsTpl'.format(tplNode))
                    else:
                        raise RuntimeError('[removeTemplateCallback] Unable to find the controlGroup for the nsTpl node {0}'.format(tplNode))
                else:
                    raise RuntimeError('[removeTemplateCallback] The nsTpl node {0} does not exist anymore'.format(tplNode))

            self.refreshTemplates(cg)

        return removedTemplates

    @undoable
    def selectTemplateCallback(self):
        """Select the templates node in the Maya scene
        :return: The selected templates
        :rtype: list
        :raises: RuntimeError the nsTpl node does not exist anymore
        """
        selectedNodes = []
        selectedItems = self.selectedItems()
        if selectedItems:
            cmds.select(cl=True)
            for treeWidgetItem in selectedItems:
                tplNode = treeWidgetItem.text(0)
                if cmds.objExists(tplNode):
                    cmds.select(tplNode, add=True)
                    selectedNodes.append(tplNode)
                else:
                    raise RuntimeError('[selectTemplateCallback] The nsTpl node {0} does not exist anymore'.format(tplNode))

        return selectedNodes

    @undoable
    def parentTemplateCallback(self):
        """Callback to parent a nsTpl
        """
        selectedItems = self.selectedItems()
        if len(selectedItems) > 1:
            parentBelow = self.actionParentBelow.isChecked()
            appyOnMember = self.actionApplyOnMember.isChecked()
            tplParent = control.ControlTemplate(selectedItems[-1].text(0))
            for i in range(len(selectedItems) - 1):
                tplChild = control.ControlTemplate(selectedItems[i].text(0))
                if not tplChild.isTemplateInRelatives(tplParent, direction='descendants'):
                    # print 'parent nsTpl', tplChild, ' to ', tplParent, ' parent below: ', parentBelow, ' appy on member: ', appyOnMember
                    tplChild.parentTemplateTo(tplParent, below=parentBelow)
                    if appyOnMember:
                        childs = tplChild.getControls(location='all')
                        if childs:
                            for child in childs:
                                cChild = control.Control(child)
                                loc = cChild.getControlLocation()
                                parents = tplParent.getControls(location=loc)
                                if not parents:  # Unable to find a parent with the same location, perhaps the parent is branch root on the middle
                                    # print 'No control parent found on location:', loc
                                    parents = tplParent.getControls(location='middle')
                                if parents:
                                    cParent = control.Control(parents[0])
                                    # print '\tparent control', cChild, ' to ', cParent, ' parent below: ', parentBelow, ' appy on member: ', appyOnMember
                                    if not cChild.isControlInRelatives(cParent, direction='descendants'):
                                        cChild.parentControlTo(cParent, below=parentBelow)

            self.refreshTemplatesCallback()

    @undoable
    def unparentTemplateCallback(self):
        """Callback to unparent a nsTpl
        """
        selectedItems = self.selectedItems()
        if len(selectedItems):
            parentBelow = self.actionParentBelow.isChecked()
            appyOnMember = self.actionApplyOnMember.isChecked()
            for i in range(len(selectedItems)):
                tpl = control.ControlTemplate(selectedItems[i].text(0))
                # print 'unparent ', tpl, ' parent below: ', parentBelow, ' appy on member: ', appyOnMember
                tpl.unparentTemplate(below=parentBelow)
                if appyOnMember:
                    controls = tpl.getControls(location='all')
                    if controls:
                        for ctrl in controls:
                            c = control.Control(ctrl)
                            c.unparentControl(below=parentBelow)

            self.refreshTemplatesCallback()


class ControlsTreeWidget(QTreeWidget, QtUtils):
    """Class to handle the controls
    """
    def __init__(self, parent=None):
        """
        """
        QTreeWidget.__init__(self, parent)
        self.sortByColumn(0, Qt.AscendingOrder)

        self.iconsPath = path.join(path.dirname(__file__), "icons")

        self.highlighted = []

        self.setDragDropMode(self.InternalMove)
        self.setDragEnabled(True)
        self.setDropIndicatorShown(True)

        self.progressBar = None
        self.treeWidgetControlGroups = None
        self.lineEditFilterControlByName = None
        self.interactiveSelectFunction = None

        # Add contextMenu
        #
        self.interactiveSelection = None

        self.removeMemberMenu = QMenu(self)
        self.removeMemberSubMenu = None

        self.parentMemberMenu = QMenu(self)
        self.parentMemberSubMenu = None

        self.unparentMemberMenu = QMenu(self)
        self.unparentMemberSubMenu = None

        self.interactiveSelection = QAction(self)
        self.interactiveSelection.setObjectName('interactiveSelectionAction')
        self.interactiveSelection.setText('Interactive Selection')
        self.interactiveSelection.setCheckable(True)
        self.interactiveSelection.triggered.connect(partial(self.saveActionCheckState, self.interactiveSelection))
        self.restoreActionCheckState(self.interactiveSelection, default=False)

        self.showFullhierarchyAction = QAction('ShowFullhierarchy', self)
        self.showFullhierarchyAction.setObjectName('ctrlShowFullhierarchy')
        self.showFullhierarchyAction.setCheckable(True)
        self.restoreActionCheckState(self.showFullhierarchyAction, default=False)
        self.showFullhierarchyAction.triggered.connect(partial(self.saveActionCheckState, self.showFullhierarchyAction))
        self.showFullhierarchyAction.triggered.connect(self.refreshControlsCallback)

        self.parentBelow = QAction('Apply Below', self)
        self.parentBelow.setObjectName('ctrlReparentBelow')
        self.parentBelow.setCheckable(True)
        self.restoreActionCheckState(self.parentBelow, default=True)
        self.parentBelow.triggered.connect(partial(self.saveActionCheckState, self.parentBelow))
        self.parentMemberMenu.addAction(self.parentBelow)
        self.unparentMemberMenu.addAction(self.parentBelow)

        self.applyOnTemplate = QAction('Apply On Template(s)', self)
        self.applyOnTemplate.setObjectName('ctrlApplyOnTemplate')
        self.applyOnTemplate.setCheckable(True)
        self.restoreActionCheckState(self.applyOnTemplate, default=True)
        self.applyOnTemplate.triggered.connect(partial(self.saveActionCheckState, self.applyOnTemplate))
        self.parentMemberMenu.addAction(self.applyOnTemplate)
        self.unparentMemberMenu.addAction(self.applyOnTemplate)

        self.removeMemberBelow = QAction('Remove Member(s) Below', self)
        self.removeMemberBelow.setObjectName('ctrlRemoveMemberBelow')
        self.removeMemberBelow.setCheckable(True)
        self.restoreActionCheckState(self.removeMemberBelow, default=True)
        self.removeMemberBelow.triggered.connect(partial(self.saveActionCheckState, self.removeMemberBelow))
        self.removeMemberMenu.addAction(self.removeMemberBelow)

        self.deleteMember = QAction('Delete Member(s)', self)
        self.deleteMember.setObjectName('ctrlDeleteMember')
        self.deleteMember.setCheckable(True)
        self.restoreActionCheckState(self.deleteMember, default=True)
        self.deleteMember.triggered.connect(partial(self.saveActionCheckState, self.deleteMember))
        self.removeMemberMenu.addAction(self.deleteMember)

        self.removeMemberMenu.addAction(self.applyOnTemplate)

        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.menuContextTreeWidgetControls)

        self.itemClicked.connect(self.controlItemClickedCallback)
        self.itemSelectionChanged.connect(self.controlItemSelectionChangedCallback)
        self.itemSelectionChanged.connect(partial(self.highlightParentCallback, self))
        self.itemExpanded.connect(self.keyExpandItemHierarchy)
        self.itemCollapsed.connect(self.keyCollapseItemHierarchy)

    def menuContextTreeWidgetControls(self, point):
        '''
        '''
        treeWidgetItem = self.currentItem()
        treeWidgetItemsList = []
        selectionLength = 0  # @UnusedVariable
        treeWidget = None  # @UnusedVariable
        currentColumn = 0  # @UnusedVariable
        if isinstance(treeWidgetItem, QTreeWidgetItem):
            treeWidgetItemsList = self.selectedItems()
            selectionLength = len(treeWidgetItemsList)  # @UnusedVariable

            treeWidget = treeWidgetItem.treeWidget()  # @UnusedVariable
            currentColumn = self.currentColumn()  # @UnusedVariable

        mainMenu = QMenu(self)

        refreshSubMenu = guiLib.Submenu('Refresh', mainMenu, self.refreshControlsCallback)  # allows the user to directly click on the menu
        mainMenu.addMenu(refreshSubMenu)
        refreshSubMenu.addAction(self.showFullhierarchyAction)

        selectSubMenu = mainMenu.addMenu('Selection')
        selectAction = selectSubMenu.addAction("Select Node(s)")
        selectAction.triggered.connect(self.selectControlCallback)

        if callable(self.interactiveSelectFunction):
            self.interactiveSelection.triggered.connect(self.interactiveSelectFunction)
            selectSubMenu.addAction(self.interactiveSelection)

        mainMenu.addSeparator()

        self.parentMemberSubMenu = guiLib.Submenu('Parent', mainMenu, self.parentControlCallback)  # allows the user to directly click on the menu
        mainMenu.addMenu(self.parentMemberSubMenu)
        self.parentMemberSubMenu.addAction(self.parentBelow)
        self.parentMemberSubMenu.addAction(self.applyOnTemplate)

        self.unparentMemberSubMenu = guiLib.Submenu('Unparent', mainMenu, self.unparentControlCallback)  # allows the user to directly click on the menu
        mainMenu.addMenu(self.unparentMemberSubMenu)
        self.unparentMemberSubMenu.addAction(self.parentBelow)
        self.unparentMemberSubMenu.addAction(self.applyOnTemplate)

        conformHierarchyAction = mainMenu.addAction("Conform hierarchy")
        conformHierarchyAction.setEnabled(False)

        mainMenu.addSeparator()

        self.removeMemberSubMenu = guiLib.Submenu('Remove Member(s)', mainMenu, self.removeMembersCallback)  # allows the user to directly click on the menu
        mainMenu.addMenu(self.removeMemberSubMenu)
        self.removeMemberSubMenu.addAction(self.removeMemberBelow)
        self.removeMemberSubMenu.addAction(self.deleteMember)
        self.removeMemberSubMenu.addAction(self.applyOnTemplate)

        mainMenu.addSeparator()

        setBindPoseAction = mainMenu.addAction('Set Bind Pose')
        setBindPoseAction.triggered.connect(self.setBindPoseCallBack)

        goToBindPoseAction = mainMenu.addAction('Go to Bind Pose')
        goToBindPoseAction.triggered.connect(self.goToBindPoseCallBack)

        resetBindPoseAction = mainMenu.addAction('Reset Bind Pose')
        resetBindPoseAction.triggered.connect(self.resetBindPoseCallBack)

        mainMenu.addSeparator()

        addPoseNodeAction = mainMenu.addAction('Add Pose Node')
        addPoseNodeAction.triggered.connect(self.addPoseNodeCallBack)

        removePoseNodeAction = mainMenu.addAction('Remove Pose Node')
        removePoseNodeAction.triggered.connect(self.removePoseNodeCallBack)

        mainMenu.addSeparator()

        action = mainMenu.addAction("Mirror Control(s)")
        action.triggered.connect(partial(self.mirrorControlCallback, False))

        action = mainMenu.addAction("Flip Control(s)")
        action.triggered.connect(partial(self.mirrorControlCallback, True))

        mainMenu.exec_(QCursor.pos())

    def controlItemClickedCallback(self, *args, **kwargs):
        '''
        '''
        # print 'controlItemClicked: ', args, kwargs

    def controlItemSelectionChangedCallback(self, *args, **kwargs):
        '''
        '''
        # print 'controlItemSelectionChangedCallback: ', args, kwargs
        del self.highlighted[:]
        selectedItems = self.selectedItems()
        if selectedItems:
            if isinstance(self.interactiveSelection, QAction):
                if self.interactiveSelection.isChecked():
                    self.interactiveSelectFunction()

    def applyFilterControl(self):
        """Apply the filter after a refresh
        """
        if isinstance(self.lineEditFilterControlByName, QLineEdit):
            pattern = self.lineEditFilterControlByName.text()
            self.filterControlsCallback(pattern)

    def filterControlsCallback(self, pattern):
        """Allows to filter by name the controls item
        :param str pattern: the shell style pattern to find
        :return: The filtered item or None
        :rtype: list or None
        """
        toShow = self.filterTreeWidget(self, pattern, verbose=False)
        return toShow

    def addControlItem(self, c=None, parent=None, showFullhierarchy=False):
        """Create a hierarchy of treeWidgetItem representing a fk control rig
        :param Control control: the control
        :parent TreeWidget or treeWidgetItem
        :return: the root level item
        :rtype: QTreeWidgetItem or None if problem
        """
        returnItem = None
        if isinstance(c, control.Control):
            if isinstance(parent, (QTreeWidget, QTreeWidgetItem)):
                # prepare the icon
                #
                res = Ressources(self.iconsPath)
                rootIcon = res.icon('root')
                poseIcon = res.icon('pose')
                groupIcon = res.icon('group')
                jointIcon = res.icon('joint')
                skIcon = res.icon('sk')

                root = c.getNode('root')
                if showFullhierarchy:
                    previousItem = parent
                    # Build root item
                    #
                    if cmds.objExists(root):
                        rootLevelItem = QTreeWidgetItem(previousItem)
                        rootLevelItem.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsDragEnabled)
                        rootLevelItem.setText(0, root)
                        rootLevelItem.setIcon(0, rootIcon)
                        previousItem = returnItem = rootLevelItem
                    # Build pose item
                    #
                    pose = c.getNode('pose')
                    if cmds.objExists(pose):
                        poseLevelItem = QTreeWidgetItem(rootLevelItem)
                        poseLevelItem.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsDragEnabled)
                        poseLevelItem.setText(0, pose)
                        poseLevelItem.setIcon(0, poseIcon)
                        previousItem = returnItem = poseLevelItem
                    # Build ctrl item
                    #
                    ctrl = c.getControl()
                    if cmds.objExists(ctrl):
                        cLevelItem = QTreeWidgetItem(previousItem)
                        cLevelItem.setText(0, ctrl)
                        if cmds.objectType(ctrl, isType='joint'):
                            cLevelItem.setIcon(0, jointIcon)
                        elif cmds.objectType(ctrl, isType='transform'):
                            cLevelItem.setIcon(0, groupIcon)

                        returnItem = cLevelItem
                    # Build sk item
                    #
                    sk = c.getNode('sk')
                    if cmds.objExists(sk):
                        skLevelItem = QTreeWidgetItem(previousItem)
                        skLevelItem.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsDragEnabled)
                        skLevelItem.setText(0, sk)
                        skLevelItem.setIcon(0, skIcon)
                else:
                    ctrl = c.getControl()
                    if cmds.objExists(ctrl):
                        cLevelItem = QTreeWidgetItem(parent)
                        # here check if this item has been built with a nsTpl and set the flags
                        #
                        if not c.getNode('root'):
                            cLevelItem.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEditable | Qt.ItemIsEnabled)

                        cLevelItem.setText(0, ctrl)
                        if cmds.objectType(ctrl, isType='joint'):
                            cLevelItem.setIcon(0, jointIcon)
                        elif cmds.objectType(ctrl, isType='transform'):
                            cLevelItem.setIcon(0, groupIcon)

                        returnItem = cLevelItem

        return returnItem

    @undoable
    def refreshControlsCallback(self):
        """Callback to refresh the controls treeWidget
        """
        if isinstance(self.treeWidgetControlGroups, QTreeWidget):
            selectedItems = self.treeWidgetControlGroups.selectedItems()
            if selectedItems:
                cgItem = selectedItems[-1]
                cg = itemToControlGroup(cgItem)
                if isinstance(cg, control.ControlGroup):
                    self.refreshControls(cg, self.showFullhierarchyAction.isChecked())
                    self.applyFilterControl()

    def refreshControls(self, cg=None, showFullhierarchy=False):
        """Refresh the templates QTreeWidget
        :param ControlGroup cg: the control group to read the templates from
        :param boolean showFullhierarchy: True to display the full fk hierarchy (root + pose + control skin)
        """
        if isinstance(cg, control.ControlGroup):
            states = self.storeTreeWidgetExpandAndSelectedState(self)
            self.clear()
            self.setDragEnabled(not showFullhierarchy)
            ###################################################################
            # rigGroup = cg.getRigGroup()
            # if cmds.objExists(rigGroup):
            ###################################################################
            # get the members of the cg
            #
            cgMembers = cg.getMembers()

            isASplit = cg.isCgASplit()
            splitLocation = cg.getSplitLocation()

            # Searching for all the topLevels controls
            #
            topLevels = []
            cTopLevels = []
            for cgMember in cgMembers:
                c = control.Control(cgMember)
                cAllParents = c.listRelativesControl(ap=True)
                if cAllParents:
                    cTopLevel = cAllParents[-1]
                else:
                    cTopLevel = c

                if cTopLevel.control not in topLevels:
                    topLevels.append(cTopLevel.control)
                    cTopLevels.append(cTopLevel)

            for cTopLevel in cTopLevels:
                cBranch = [cTopLevel]
                allDescendants = cTopLevel.listRelativesControl(ad=True)
                if allDescendants:
                    cBranch += allDescendants

                if isinstance(self.progressBar, QProgressBar):
                    self.progressBar.setMinimum(0)
                    self.progressBar.setMaximum(len(cBranch))
                    self.progressBar.setVisible(True)

                count = 0
                data = {}
                for c in cBranch:
                    if isASplit and c.getControlLocation() != splitLocation:
                        continue

                    parentItem = self  # in case of problem
                    cAllParents = c.listRelativesControl(ap=True)
                    for cParent in cAllParents:
                        if showFullhierarchy:
                            node = cParent.getNode('sk')
                        else:
                            node = cParent.getControl()

                        parentItems = data.get(node)
                        if parentItems:
                            parentItem = parentItems[0]
                            break

                    parentItem = self.addControlItem(c, parentItem, showFullhierarchy)

                    # ======================================================
                    # Example pour les lignes suivantes
                    # if not root in branch.keys():  # branch.has_key(root)
                    #     branch[root] = []
                    # branch[root].append(dag)
                    # ======================================================

                    if showFullhierarchy:
                        data.setdefault(c.getNode('sk'), []).append(parentItem)
                    else:
                        data.setdefault(c.getControl(), []).append(parentItem)

                    count += 1
                    if isinstance(self.progressBar, QProgressBar):
                        self.progressBar.setValue(count)

                if isinstance(self.progressBar, QProgressBar):
                    self.progressBar.reset()
                    self.progressBar.setVisible(False)

            self.restoreTreeWidgetExpandAndSelectedState(self, states)

    @undoable
    def selectControlCallback(self):
        """Select the node in the Maya scene
        :return: The selected nodes
        :rtype: list
        :raises: RuntimeError the node does not exist anymore
        """
        selectedNodes = []
        selectedItems = self.selectedItems()
        if selectedItems:
            cmds.select(cl=True)
            for treeWidgetItem in selectedItems:
                node = treeWidgetItem.text(0)
                if cmds.objExists(node):
                    cmds.select(node, add=True)
                    selectedNodes.append(node)
                else:
                    raise RuntimeError('[selectNodeCallback] The node {0} does not exist anymore'.format(node))

        return selectedNodes

    @undoable
    def parentControlCallback(self):
        """Callback to reparent a control node
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            # filter the selection
            controls = []
            for item in selectedItems:
                node = item.text(0)
                if cmds.objExists(node):
                    if typeLib.ObjectType(node).isOfType('control'):
                        controls.append(node)

            below = self.parentBelow.isChecked()
            appyOnTemplate = self.applyOnTemplate.isChecked()
            if len(controls) >= 2:
                parentControl = controls[-1]
                cParentControl = control.Control(parentControl)
                childControls = controls[:-1]
                for childControl in childControls:
                    cChildControl = control.Control(childControl)
                    if not cChildControl.isControlInRelatives(cParentControl, direction='descendants'):
                        cChildControl.parentControlTo(cParentControl, below)
                        if appyOnTemplate:
                            tplNode = cChildControl.getNode('nsTpl')
                            tplNodeParent = cParentControl.getNode('nsTpl')
                            if cmds.objExists(tplNode) and cmds.objExists(tplNodeParent):
                                tpl = control.ControlTemplate(tplNode)
                                tplParent = control.ControlTemplate(tplNodeParent)
                                tpl.parentTemplateTo(tplParent, below=below)

                self.refreshControlsCallback()

    @undoable
    def unparentControlCallback(self):
        """Callback to unparent a control node
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            # filter the selection
            controls = []
            for item in selectedItems:
                node = item.text(0)
                if cmds.objExists(node):
                    if typeLib.ObjectType(node).isOfType('control'):
                        controls.append(node)

            below = self.parentBelow.isChecked()
            appyOnTemplate = self.applyOnTemplate.isChecked()
            if len(controls):
                for c in controls:
                    cControl = control.Control(c)
                    cControl.unparentControl(below)
                    if appyOnTemplate:
                        tplNode = cControl.getNode('nsTpl')
                        if cmds.objExists(tplNode):
                            tpl = control.ControlTemplate(tplNode)
                            tpl.unparentTemplate(below=below)

                self.refreshControlsCallback()

    def dropEvent(self, event):
        '''
        '''
        if event.source() == self:
            QAbstractItemView.dropEvent(self, event)

    def dropMimeData(self, parent, row, data, action):
        # print 'dropMimeData: ', parent, row, data, action
        if action == Qt.MoveAction:
            return self.moveControlSelection(parent, row)
        return False

    @undoable
    def moveControlSelection(self, parent, position):
        '''
        Si deplacement et non reparent, position represent le nouvel index de l'item
        '''
        selection = [QtCore.QPersistentModelIndex(i) for i in self.selectedIndexes()]
        # print 'selection: ', selection
        parent_index = self.indexFromItem(parent)
        if parent_index in selection:
            return False
        # save the drop location in case it gets moved
        #
        target = self.model().index(position, 0, parent_index).row()
        # print 'target: ', target
        if target < 0:
            target = position
        # remove the selected items
        #
        taken = []
        for index in reversed(selection):
            item = self.itemFromIndex(QtCore.QModelIndex(index))
            if item is None or item.parent() is None:
                taken.append(self.takeTopLevelItem(index.row()))
            else:
                taken.append(item.parent().takeChild(index.row()))

        # print 'taken: ', taken

        cControlParent = None
        if parent is not None:
            controlParentName = parent.text(0)
            try:
                cControlParent = control.Control(controlParentName)
            except:
                raise RuntimeError('Control named {0} does not exist anymore, refresh the treeView'.format(controlParentName))

        for treeWidgetItem in taken:
            if treeWidgetItem is not None:
                controlName = treeWidgetItem.text(0)
                try:
                    cControl = control.Control(controlName)
                    tplNode = cControl.getNode('nsTpl')
                    if cControlParent:
                        cControl.parentControlTo(cControlParent, below=True)
                        # Add code to handle the drag result on the templates
                        #
                        tplParentNode = cControlParent.getNode('nsTpl')
                        if self.applyOnTemplate.isChecked() and cmds.objExists(tplNode) and cmds.objExists(tplParentNode):
                            tpl = control.ControlTemplate(tplNode)
                            tplParent = control.ControlTemplate(tplParentNode)
                            if not tplParent.isTemplateParentOf(tpl):
                                tpl.parentTemplateTo(tplParent, below=True)
                    else:
                        cControl.unparentControl(below=True)
                        # Add code to handle the drag result on the templates
                        #
                        if self.applyOnTemplate.isChecked() and cmds.objExists(tplNode):
                            tpl = control.ControlTemplate(tplNode)
                            tpl.unparentTemplate(below=True)

                    if parent is not None:
                        parent.setExpanded(True)

                    # print 'reparenting: ', treeWidgetItem.text(0)
                except:
                    raise RuntimeError('Control named {0} does not exist anymore, refresh the treeView'.format(controlName))

        # insert the selected items at their new positions
        while taken:
            if position == -1:
                # append the items if position not specified
                #
                if parent_index.isValid():
                    parent.insertChild(parent.childCount(), taken.pop(0))
                else:
                    self.insertTopLevelItem(self.topLevelItemCount(), taken.pop(0))
            else:
                # insert the items at the specified position
                #
                if parent_index.isValid():
                    parent.insertChild(min(target, parent.childCount()), taken.pop(0))
                else:
                    self.insertTopLevelItem(min(target, self.topLevelItemCount()), taken.pop(0))

        for i in range(self.columnCount()):
            self.resizeColumnToContents(i)

        return True

    @undoable
    def removeMembersCallback(self):
        """Remove the memvers
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            removeMemberBelow = self.removeMemberBelow.isChecked()
            deleteMember = self.deleteMember.isChecked()
            applyOnTemplate = self.applyOnTemplate.isChecked()

            for item in selectedItems:
                controlName = item.text(0)
                if cmds.objExists(controlName):
                    c = control.Control(controlName)
                    cg = c.getControlGroup()
                    cg.removeMember(c.getControl(), below=removeMemberBelow, deleteMember=deleteMember, removeTemplate=applyOnTemplate, progressBar=self.progressBar)

            self.refreshControlsCallback()

    @undoable
    def setBindPoseCallBack(self):
        """Set the bindPose of the selected controls
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            for item in selectedItems:
                controlName = item.text(0)
                if cmds.objExists(controlName):
                    c = control.Control(controlName)
                    c.setBindPose()

    @undoable
    def goToBindPoseCallBack(self):
        """Go to the saved bindPose of the selected controls
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            for item in selectedItems:
                controlName = item.text(0)
                if cmds.objExists(controlName):
                    c = control.Control(controlName)
                    c.goToBindPose()

    @undoable
    def resetBindPoseCallBack(self):
        """Reset the bindPose of the selected controls to the default values of the attributes
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            for item in selectedItems:
                controlName = item.text(0)
                if cmds.objExists(controlName):
                    c = control.Control(controlName)
                    c.resetBindPose()

    @undoable
    def addPoseNodeCallBack(self):
        """Add a pose node to the control
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            for item in selectedItems:
                controlName = item.text(0)
                if cmds.objExists(controlName):
                    c = control.Control(controlName)
                    c.addPoseNode()

            self.refreshControlsCallback()

    @undoable
    def removePoseNodeCallBack(self):
        """Remove a pose node to the control
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            for item in selectedItems:
                controlName = item.text(0)
                if cmds.objExists(controlName):
                    c = control.Control(controlName)
                    c.removePoseNode(deleteInputs=True, verbose=False)

            self.refreshControlsCallback()

    @undoable
    def mirrorControlCallback(self, flip=False):
        """
        Mirror a control to its corresponding mirror
        :param boolean flip: if true, perform a flip in place of a mirror
        """
        selectedItems = self.selectedItems()
        if selectedItems:
            for item in selectedItems:
                controlName = item.text(0)
                if cmds.objExists(controlName):
                    c = control.Control(controlName)
                    c.mirrorPose(restorePose=False, flip=flip, verbose=False)


def itemToControlGroup(treeWidgetItem):
    '''
    Convert an item from the treeWidget to the corresponding controlGroup
    :param QTreeWidgetItem treeWidgetItem: the QTreeWidgetItem from the controlGroups QTreeWidget
    '''
    cg = ''
    if isinstance(treeWidgetItem, QTreeWidgetItem):
        cgName = treeWidgetItem.text(0)
        controlGroups = control.getNamedControlGroups(cgName)
        if controlGroups:
            cg = controlGroups[0]

    return cg







