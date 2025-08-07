# -*- coding: utf-8 -*-
'''
Created on 11 nov. 2015

@author: ogeorges
'''
from functools import partial
from maya.OpenMayaUI import MQtUtil
from os import path

from uas.common.ui.qt_abstraction import Qt
from uas.common.ui.qt_abstraction import QTreeWidget, QTreeWidgetItem, QDialog, QMainWindow, \
    QFont, QCheckBox, QButtonGroup
import shiboken2 as shiboken

import maya.cmds as cmds
from foundations import nameLib, guiLib
from foundations.guiLib import QtUtils, Ressources
from matching import Ui_DialogMatching


__author__ = 'Olivier Georges'
__copyright__ = 'Copyright (C) 2015 - UBISOFT MOTION PICTURES'
__maintainer__ = 'Olivier Georges'
__email__ = 'olivier.georges@ubisoft.com'
__status__ = 'Alpha 0.1'
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class MatchingUI(QDialog, Ui_DialogMatching, QtUtils):
    """Class to list the controlGroups
    """
    def __init__(self, sourceNodes=None, destinationNodes=None, parent=None, modal=False):
        '''
        '''
        parent = parent or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QDialog.__init__(self, parent)
        self.setupUi(self)
        # define icons path
        #
        self.iconsPath = path.join(path.dirname(__file__), "icons")
        # UI update
        #
        ressource = Ressources(self.iconsPath)
        self.setWindowIcon(ressource.icon('matchingUI'))

        # ButtonGroup creation
        #
        self.methodGrp = QButtonGroup(self)
        self.methodGrp.setObjectName('buttonGroupMethod')
        self.methodGrp.addButton(self.radioButtonNomenclature)
        self.methodGrp.addButton(self.radioButtonDistanceLevenshtein)
        self.methodGrp.setExclusive(True)

        self.pushButtonMatch.setIcon(ressource.icon('match'))
        self.pushButtonUnmatch.setIcon(ressource.icon('unmatch'))
        self.progressBarMatching.setVisible(False)
        # class variable
        #
        self.sourceNodes = []
        self.destinationNodes = []
        self.method = 'Nomenclature'
        self.criterias = []
        self.matching = {}
        # OptionVar restauration
        #

        self.isOptionVarExistsForWidget(self.checkBoxShortName)
        self.isOptionVarExistsForWidget(self.checkBoxNoPrefixName)
        self.isOptionVarExistsForWidget(self.checkBoxNoSuffixName)
        self.isOptionVarExistsForWidget(self.checkBoxBaseName)

        # self.isOptionVarExistsForWidget(self.radioButtonNomenclature)
        # self.isOptionVarExistsForWidget(self.radioButtonDistanceLevenshtein)

        self.isOptionVarExistsForWidget(self.checkBoxAutoMatch, verbose=False)

        self.fillCriterias()
        # callbacks
        #
        self.checkBoxAutoMatch.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxAutoMatch))

        self.lineEditFilterSourceNodes.textChanged.connect(partial(self.filterCallback, self.lineEditFilterSourceNodes, self.treeWidgetSourceNodes))
        self.lineEditFilterDestinationNodes.textChanged.connect(partial(self.filterCallback, self.lineEditFilterDestinationNodes, self.treeWidgetDestinationNodes))

        self.treeWidgetSourceNodes.itemSelectionChanged.connect(self.treeWidgetItemSelectionChanged)
        self.treeWidgetDestinationNodes.itemClicked.connect(self.treeWidgetItemClicked)

        self.pushButtonMatch.clicked.connect(self.matchCallback)
        self.pushButtonUnmatch.clicked.connect(self.unmatchCallback)

        self.setSources(sourceNodes)
        self.setDestinations(destinationNodes)

        self.checkBoxShortName.clicked.connect(self.updateCriterias)
        self.checkBoxShortName.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxShortName))

        self.checkBoxNoPrefixName.clicked.connect(self.updateCriterias)
        self.checkBoxNoPrefixName.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxNoPrefixName))

        self.checkBoxNoSuffixName.clicked.connect(self.updateCriterias)
        self.checkBoxNoSuffixName.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxNoSuffixName))

        self.checkBoxBaseName.clicked.connect(self.updateCriterias)
        self.checkBoxBaseName.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxBaseName))

        self.methodGrp.buttonClicked.connect(partial(
            guiLib.buttonGroupClickedCallback, self.methodGrp, 'method', self))
        self.restoreButtonGroupCheck(self.methodGrp, defaultIdChecked=self.methodGrp.id(self.radioButtonNomenclature))
        self.methodGrp.buttonClicked.connect(partial(self.buttonGroupClickedCallback, self.methodGrp))

        self.matchingCallback(progressBar=self.progressBarMatching)
        # Refresh of the tree
        #
        self.refreshNodesCallback(self.lineEditFilterSourceNodes, self.treeWidgetSourceNodes, side='source', nodesList=self.sourceNodes)
        self.refreshNodesCallback(self.lineEditFilterDestinationNodes, self.treeWidgetDestinationNodes, side='destination', nodesList=self.destinationNodes)

        self.pushButtonReMatch.clicked.connect(partial(self.matchingCallback, self.progressBarMatching))
        self.pushButtonReMatch.clicked.connect(self.treeWidgetSourceNodes.clear)
        self.pushButtonReMatch.clicked.connect(self.treeWidgetDestinationNodes.clear)
        self.pushButtonReMatch.clicked.connect(partial(self.refreshNodesCallback, self.lineEditFilterSourceNodes, self.treeWidgetSourceNodes, side='source', nodesList=self.sourceNodes))
        self.pushButtonReMatch.clicked.connect(partial(self.refreshNodesCallback, self.lineEditFilterDestinationNodes, self.treeWidgetDestinationNodes, side='destination', nodesList=self.destinationNodes))

        if modal:
            self.setWindowModality(Qt.ApplicationModal)

        self.show()

    def exec_(self, *args, **kwargs):
        v = QDialog.exec_(self, *args, **kwargs)
        return self.matching, v

    def filterCallback(self, lineEdit, treeWidget, *args):
        """Allows to filter by name the cg group item
        :param str pattern: the shell style pattern to find
        :return: The filtered item or None
        :rtype: list or None
        """
        pattern = lineEdit.text()
        toShow = self.filterTreeWidget(treeWidget, pattern, verbose=False)
        return toShow

    def fillCriterias(self):
        """
        Fill the criterias list
        """
        checkBoxChildren = self.widgetCriterias.findChildren(QCheckBox)
        if checkBoxChildren:
            for checkBox in checkBoxChildren:
                self.setCriteria(checkBox)

    def updateCriterias(self):
        """
        Update the criretias list
        """
        sender = self.sender()
        if isinstance(sender, QCheckBox):
            self.setCriteria(sender)

    def setCriteria(self, checkBox):
        """
        Set the current matching criteria base on the checkBox text
        :param checkBox:
        """
        if isinstance(checkBox, QCheckBox):
            criteria = checkBox.text()
            if checkBox.isChecked():
                if criteria not in self.criterias:
                    self.criterias.append(criteria)
            elif not checkBox.isChecked():
                if criteria in self.criterias:
                    self.criterias.remove(criteria)

    def matchCallback(self):
        """
        Call each time the user click on the match pushButton
        """
        sourceNodeItem = self.treeWidgetSourceNodes.currentItem()
        destNodeItem = self.treeWidgetDestinationNodes.currentItem()
        if sourceNodeItem and destNodeItem:
            sourceNode = sourceNodeItem.text(0)
            destNode = destNodeItem.text(0)
            # First thing to do, unmatch nodes already matched to sourceNode
            #
            self.unmatchCallback()
            # Now set the match between source and dest
            #
            self.matching[sourceNode] = destNode
            self.lineEditMatched.setText(sourceNode)
            self.refreshItems(sourceNodeItem, destNodeItem)

    def unmatchCallback(self):
        """
        Call each time the user click on the unmatch pushButton
        """
        sourceNodeItem = self.treeWidgetSourceNodes.currentItem()
        destNodeItem = self.treeWidgetDestinationNodes.currentItem()
        if sourceNodeItem and destNodeItem:
            sourceNode = sourceNodeItem.text(0)
            destNode = destNodeItem.text(0)
            destMatched = self.matching.get(sourceNode, None)
            if destMatched:
                foundItems = self.treeWidgetDestinationNodes.findItems(destMatched, Qt.MatchContains | Qt.MatchRecursive) or []
                for foundItem in foundItems:
                    self.matching.pop(sourceNode, None)
                    self.refreshItems(sourceNodeItem, foundItem)

            matchingCopy = self.matching.copy()
            for key, value in matchingCopy.iteritems():
                if value == destNode:
                    foundItems = self.treeWidgetSourceNodes.findItems(key, Qt.MatchContains | Qt.MatchRecursive) or []
                    for foundItem in foundItems:  # in our case, there will be only one iteration, because of the selection mode of the treeWidgets source and destination
                        self.matching.pop(key, None)
                        self.refreshItems(foundItem, destNodeItem)

    def treeWidgetItemSelectionChanged(self, *args):
        """
        Called each time an item selection in a treeWidget is changed
        """
        sender = self.sender()
        if sender is self.treeWidgetSourceNodes:
            nodeItem = self.treeWidgetSourceNodes.currentItem()
            node = nodeItem.text(0)
            matched = self.matching.get(node, 'N/A')
            self.lineEditMatched.setText(matched)
            if not self.checkBoxAutoMatch.checkState():
                return
            self.treeWidgetDestinationNodes.clearSelection()
            foundItems = self.treeWidgetDestinationNodes.findItems(matched, Qt.MatchContains | Qt.MatchRecursive) or []
            self.treeWidgetDestinationNodes.blockSignals(True)
            for foundItem in foundItems:
                if foundItem.text(0) == matched:
                    foundItem.setSelected(True)
            self.treeWidgetDestinationNodes.blockSignals(False)

    def treeWidgetItemClicked(self, *args):
        """
        Called each time an item is clicked in a treeWidget
        """
        if not self.checkBoxAutoMatch.checkState():
            return
        sender = self.sender()
        if sender is self.treeWidgetDestinationNodes:
            self.blockSignals(True)
            destItem = args[0]
            node = destItem.text(0)
            # check if it has already been matched
            #
            alreadyMatched = False
            matchingCopy = self.matching.copy()
            for key, value in matchingCopy.iteritems():
                if value == node:
                    foundItems = self.treeWidgetSourceNodes.findItems(key, Qt.MatchContains | Qt.MatchRecursive) or []
                    for sourceItem in foundItems:  # in our case, there will be only one iteration, because of the selection mode of the treeWidgets source and destination
                        self.matching.pop(key, None)
                        self.refreshItems(sourceItem, destItem)
                        destItem.setSelected(False)

                    self.lineEditMatched.setText('N/A')
                    alreadyMatched = True
                    break

            if not alreadyMatched:
                selectedItems = self.treeWidgetSourceNodes.selectedItems()
                if selectedItems:
                    sourceItem = selectedItems[0]
                    # break the matching
                    #
                    sourceMatched = sourceItem.text(0)
                    destMatched = self.matching.get(sourceMatched, None)
                    if destMatched:
                        foundItems = self.treeWidgetDestinationNodes.findItems(destMatched, Qt.MatchContains | Qt.MatchRecursive) or []
                        for otherItem in foundItems:
                            self.matching.pop(sourceMatched, None)
                            self.refreshItems(sourceItem, otherItem)
                            destItem.setSelected(False)
                    # now create the new match
                    #
                    self.matching[sourceMatched] = node
                    self.refreshItems(sourceItem, destItem)
                    destItem.setSelected(True)
                    self.lineEditMatched.setText(node)

            self.blockSignals(False)

    def refreshItems(self, sourceItem, destItem):
        """
        Refresh the display of an item
        :param sourceItem: The source item
        :param destItem: the destination item
        :param state: match or ummatch
        """
        res = Ressources(self.iconsPath)
        items = [sourceItem, destItem]
        for item in items:
            if isinstance(item, QTreeWidgetItem):
                font = item.font(0)
                if item.text(0) in self.matching.keys() or item.text(0) in self.matching.values():
                    iconName = 'matched'
                    font.setItalic(True)
                    font.setBold(True)
                    if item.text(0) in self.matching.keys():
                        item.setText(2, self.matching[item.text(0)])
                else:
                    iconName = 'unmatched'
                    font.setItalic(False)
                    font.setBold(False)
                    if item.text(0) not in self.matching.keys():
                        item.setText(2, 'N/A')

                cgIcon = res.icon(iconName)
                item.setIcon(0, cgIcon)
                item.setFont(0, font)

                treeWidgetNodes = item.treeWidget()
                treeWidgetNodes.resizeColumnToContents(0)
                width = treeWidgetNodes.columnWidth(0)
                treeWidgetNodes.setColumnWidth(0, (width + 10))

    def refreshNodesCallback(self, lineEditFilter, treeWidgetNodes, side, nodesList=None):
        """Refresh the nodes
        """
        for node in nodesList:
            self.addItem(node, side, parent=treeWidgetNodes)

        columnCount = treeWidgetNodes.columnCount()
        for i in range(columnCount):
            treeWidgetNodes.resizeColumnToContents(i)
            width = treeWidgetNodes.columnWidth(i)
            treeWidgetNodes.setColumnWidth(i, (width + 10))

        self.filterCallback(lineEditFilter, treeWidgetNodes)

    def addItem(self, node, side, parent=None):
        '''
        Add an item in the QTreeWidget
        :param node: the node name
        :param parent QTreeWidget
        :return: The new QTreeWidgetItem
        :rtype: QTreeWidgetItem
        '''
        nodeItem = None
        if isinstance(parent, QTreeWidget):
            nodeItem = QTreeWidgetItem(parent)
            nodeItem.setText(0, node)

            res = Ressources(self.iconsPath)
            iconName = 'unmatched'
            if side == 'source':
                if node in self.matching.keys():
                    iconName = 'matched'
                    nodeItem.setText(2, self.matching[node])
                else:
                    nodeItem.setText(2, 'N/A')
            elif side == 'destination':
                if node in self.matching.values():
                    iconName = 'matched'

            cgIcon = res.icon(iconName)
            nodeItem.setIcon(0, cgIcon)

            font = QFont()
            font = nodeItem.font(0)
            if iconName == 'matched':
                font.setItalic(True)
                font.setBold(True)
            else:
                font.setItalic(False)
                font.setBold(False)

            nodeItem.setFont(0, font)

            nodeItem.setText(1, 'N/A')
            if cmds.objExists(node):
                nodeItem.setText(1, cmds.nodeType(node))

        return nodeItem

    def setSources(self, sourceNodes=None):
        """
        Fill the sources
        :param sourcesNodes: list of maya nodes
        """
        if isinstance(sourceNodes, (tuple, list)):
            self.sourceNodes = list(set(sourceNodes[:]))

    def setDestinations(self, destinationNodes=None):
        """
        Fill the destinations
        :param destinationsNodes: list of maya nodes
        """
        if isinstance(destinationNodes, (tuple, list)):
            self.destinationNodes = list(set(destinationNodes[:]))

    def matchingCallback(self, progressBar=None):
        """
        Proceed a matching to fill the matching dictionnary
        criterias = ['shortName', 'noPrefixName', 'noSuffixName', 'baseName']
        """
        self.matching = nameLib.nodesMatcher(self.sourceNodes, self.destinationNodes, self.method, self.criterias, verbose=False, progressBar=progressBar)












