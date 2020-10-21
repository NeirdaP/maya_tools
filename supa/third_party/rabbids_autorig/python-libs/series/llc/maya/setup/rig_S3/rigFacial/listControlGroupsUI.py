# -*- coding: utf-8 -*-
'''
Created on 31 août 2015

@author: ogeorges
'''
from functools import partial
from maya.OpenMayaUI import MQtUtil
from os import path

from uas.common.ui.qt_abstraction import QTreeWidget, QTreeWidgetItem, \
    QLineEdit, \
    QDialog, QMainWindow
#import shiboken

from listControlGroups import Ui_listControlGroups
from core import control
from foundations import typeLib
from foundations.guiLib import QtUtils, Ressources

__author__ = 'Olivier Georges'
__copyright__ = 'Copyright (C) 2015 - UBISOFT MOTION PICTURES'
__maintainer__ = 'Olivier Georges'
__email__ = 'olivier.georges@ubisoft.com'
__status__ = 'Alpha 0.1'
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class ListControlGroupsUI(QDialog, Ui_listControlGroups, QtUtils):
    """Class to list the controlGroups
    """
    def __init__(self, parent=None):
        '''
        '''
        parent = parent #or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QDialog.__init__(self, parent)
        self.setupUi(self)
        # define icons path
        #
        self.iconsPath = path.join(path.dirname(__file__), "icons")
        # callbacks
        #
        self.lineEditFilterCgByName.textChanged.connect(self.filterCgCallback)
        self.treeWidgetControlGroups.itemExpanded.connect(self.keyExpandItemHierarchy)
        self.treeWidgetControlGroups.itemCollapsed.connect(self.keyCollapseItemHierarchy)
        # Refresh of the tree
        #
        self.refreshControlGroupsCallback()
        self.show()

    def exec_(self, *args, **kwargs):
        v = QDialog.exec_(self, *args, **kwargs)
        items = self.treeWidgetControlGroups.selectedItems()
        return [x.text(0) for x in items], v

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
        toShow = self.filterTreeWidget(self.treeWidgetControlGroups, pattern, verbose=False)
        return toShow

    def refreshControlGroupsCallback(self):
        """Refresh the control groups treeWidget
        """
        cgTopLevels = control.getSceneTopLevelControlGroups()
        for cgTopLevel in cgTopLevels:
            cgTopLevelItem = self.addCgItem(cgTopLevel, self.treeWidgetControlGroups)
            cgAllDescendants = cgTopLevel.listRelativesCg(ad=True)
            cgSorted = control.sortControlGroupsByHierarchyDepth(cgAllDescendants)
            if len(cgSorted):
                cgTopLevelItem.setExpanded(True)

                for cg in cgSorted:
                    cgParents = cg.listRelativesCg(parent=True)
                    if cgParents:
                        parentGroup = cgParents[0].getControlGroup()
                        parentItems = self.treeWidgetSearchItems(parentGroup, self.treeWidgetControlGroups, column=0)
                        if parentItems:
                            cgItem = self.addCgItem(cg, parentItems[0])  # @UnusedVariable cgItem
                            parentItems[0].setExpanded(True)

        columnCount = self.treeWidgetControlGroups.columnCount()
        for i in range(columnCount):
            self.treeWidgetControlGroups.resizeColumnToContents(i)

        self.applyFilterCg()

    def addCgItem(self, cg, parent=None):
        '''
        Add a cg item in the control groups QTreeWidget
        :param cg ControlGroup: the control group to add
        :param parent QTreeWidget or QTreeWidgetItem: the relative under which parent the new item
        :return: The new QTreeWidgetItem
        :rtype: QTreeWidgetItem
        '''
        cgItem = None
        if typeLib.ObjectType(cg).isOfType('controlGroup'):
            if isinstance(parent, QTreeWidget) or isinstance(parent, QTreeWidgetItem):
                cgItem = QTreeWidgetItem(parent)
                cgItem.setText(0, cg.getControlGroup())

                res = Ressources(self.iconsPath)
                cgIcon = res.icon('cgGroup')
                cgItem.setIcon(0, cgIcon)

                cgItem.setText(1, cg.getControlGroupName())

        return cgItem

