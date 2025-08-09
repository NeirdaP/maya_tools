# -*- coding: utf-8 -*-
'''
Created on 5 d�c. 2014

@author: ogeorges
'''
from maya.OpenMayaUI import MQtUtil
from os import path

from uas.common.ui.qt_abstraction import Qt, QPoint, QSize, QElapsedTimer
from uas.common.ui.qt_abstraction import QDockWidget, QWidget, QVBoxLayout, QMainWindow, \
    QLineEdit, QCheckBox, QDoubleSpinBox, QComboBox, QSlider, QButtonGroup, \
    QAbstractSpinBox, QAbstractButton, QTreeWidgetItemIterator, QTreeWidget, \
    QIcon, QMoveEvent, QResizeEvent, QSplitter, QTreeWidgetItem, QAction, QMenu, \
    QApplication, QGroupBox, QSpinBox, QActionGroup, QRadioButton
import shiboken2 as shiboken

import fnmatch as fnmatch
import maya.cmds as cmds
import attributeLib


__author__ = 'Olivier Georges'
__copyright__ = 'Copyright (C) 2014 - UBISOFT MOTION PICTURES'
__maintainer__ = 'Olivier Georges'
__email__ = 'olivier.georges@ubisoft.com'
__status__ = 'Alpha 0.1'
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class Ressources(object):
    """Class used to incorporate icons in UI
    """
    def __init__(self, directory=None):
        if isinstance(directory, basestring) and path.isdir(directory):
            self._iconPath = directory
        else:
            self._iconPath = path.join(path.dirname(__file__), "icons")

    def icon(self, name):
        iconFile = path.join(self._iconPath, name + ".png")
        icon = QIcon()
        if path.isfile(iconFile):
            icon = QIcon(iconFile)

        return icon


class Submenu(QMenu):  # Override the submenu class
    def __init__(self, name, parentMenu, parentCallback=None):
        QMenu.__init__(self, name)
        self.parentMenu = parentMenu
        self.parentCallback = parentCallback

    def mouseReleaseEvent(self, event):  # Catch mouseRelease Events
        QMenu.mouseReleaseEvent(self, event)
        if not self.rect().contains(event.pos()):
            # print("Parent Selected")
            if callable(self.parentCallback):
                self.parentCallback()
            self.parentMenu.hide()  # If the parent was selected, hide it
        # else:  # Likely ignore these
        #    print("Parent NOT Selected")


class QtUtils(object):
    '''
    '''
    def retreiveAttributeSID(self, a):
        '''
        Return the name of a Qt wifget
        '''
        for k, v in self.__dict__.iteritems():
            if a is v:
                return k

    def clearLayout(self, layout):
        if layout is not None:
            while layout.count():
                child = layout.takeAt(0)
                if child.widget() is not None:
                    child.widget().deleteLater()
                elif child.layout() is not None:
                    self.clearLayout(child.layout())

    def findFirstParentQtWidgetOfType(self, widget, widgetType, timeOut=1000, verbose=False):
        """Search for parents widget of type
        :param QWidget widget: where the iteration begin
        :param QWidget widgetType: the type of QWidget
        :return: The first QWidget found of type widgetType
        :rtype: QWidget or None
        """
        timer = QElapsedTimer()
        timer.start()
        parentWidget = None
        widgetFound = False
        if verbose:
            print widget.objectName(), widget.__class__.__name__, timer.elapsed()
        while not widgetFound and timer.elapsed() < timeOut:
            try:
                parentWidget = widget.parent()
            except:
                return None

            if isinstance(parentWidget, widgetType):
                widgetFound = True
            elif parentWidget is None:
                return parentWidget
            else:
                widget = parentWidget

            if verbose:
                print parentWidget.objectName(), parentWidget.__class__.__name__, timer.elapsed()

        return parentWidget

    def getTreeWidgetTopLevelItem(self, treeWidgetItem):
        '''
        '''
        item = treeWidgetItem
        while(item.parent()):
            item = item.parent()

        return(item.text(0))

    def getFullName(self, widget):
        '''
        '''
        #ptr = long(shiboken.getCppPointer(widget)[0])
        ptr = self.parent
        return MQtUtil.fullName(ptr)

    def isOptionVarExistsForWidget(self, widget, verbose=False):
        '''
        Generic method to test is an optionVar exists for the supplied widget
        '''
        # widgetName = self.retreiveAttributeSID(widget)
        widgetName = widget.objectName()
        oVar = widgetName + 'OptionVar'
        if verbose:
            print('Widget {0}: ({1}, '.format(widgetName, oVar)),

        if cmds.optionVar(exists=oVar):
            value = cmds.optionVar(query=oVar)
            if verbose:
                print('{0})'.format(value))
            if isinstance(widget, QLineEdit):
                widget.setText(value)
            elif isinstance(widget, QCheckBox):
                widget.setChecked(value)
            elif isinstance(widget, QRadioButton):
                widget.setChecked(value)
            elif isinstance(widget, QDoubleSpinBox):
                widget.setValue(value)
            elif isinstance(widget, QSpinBox):
                widget.setValue(value)
            elif isinstance(widget, QComboBox):
                widget.setCurrentIndex(value)
            elif isinstance(widget, QSlider):
                widget.setValue(value)
            elif isinstance(widget, QButtonGroup):
                button = widget.button(value)
                button.setChecked(True)
            elif isinstance(widget, QGroupBox):
                if widget.isCheckable():
                    widget.setChecked(value)

    def collapseState(self, toolButton, frame, direction='horizontal'):
        '''
        Setter for the collapse state of the frames, retreive the value from an optionVar if exists
        '''
        # mapArrow = {True: Qt.DownArrow, False: Qt.RightArrow}
        mapArrow = {'horizontal': {True: Qt.DownArrow, False: Qt.RightArrow}, 'vertical': {True: Qt.RightArrow, False: Qt.LeftArrow}}
        state = True

        toolButtonName = toolButton.objectName()
        oVar = toolButtonName + 'OptionVar'

        if cmds.optionVar(exists=oVar):
            state = cmds.optionVar(query=oVar)

        frame.setVisible(state)
        # toolButton.setArrowType(mapArrow[state])
        toolButton.setArrowType(mapArrow[direction][state])
        cmds.optionVar(iv=(oVar, state))

    def setCollapseState(self, toolButton, frame, state, direction='horizontal'):
        '''
        Setter for the collapse state of the frames
        '''
        # mapArrow = {True: Qt.DownArrow, False: Qt.RightArrow}
        mapArrow = {'horizontal': {True: Qt.DownArrow, False: Qt.RightArrow}, 'vertical': {True: Qt.RightArrow, False: Qt.LeftArrow}}

        toolButtonName = toolButton.objectName()
        oVar = toolButtonName + 'OptionVar'

        frame.setVisible(not state)
        toolButton.setArrowType(mapArrow[direction][not state])
        cmds.optionVar(iv=(oVar, not state))

    def isCollapse(self, frame):
        '''
        If a frame is invisible, we considere it as a collapsed frame
        '''
        return (not frame.isVisible())

    def setTabWidgetIndex(self, tabWidget, tabIdx):
        '''
        '''
        tabWidgetName = tabWidget.objectName()
        oVar = tabWidgetName + 'OptionVar'
        cmds.optionVar(iv=(oVar, tabIdx))

    def restoreTabWidgetIndex(self, tabWidget):
        '''
        '''
        tabWidgetName = tabWidget.objectName()
        oVar = tabWidgetName + 'OptionVar'
        tabIdx = 0
        if cmds.optionVar(exists=oVar):
            tabIdx = cmds.optionVar(query=oVar)
        tabWidget.setCurrentIndex(tabIdx)

    def toggleCollapseCallback(self, toolButton, frame, direction='horizontal'):
        '''
        Generic callback to collapse frame layout and same the collapsa stet in an optionVar
        '''
        # mapArrow = {True: Qt.DownArrow, False: Qt.RightArrow}
        mapArrow = {'horizontal': {True: Qt.DownArrow, False: Qt.RightArrow}, 'vertical': {True: Qt.RightArrow, False: Qt.LeftArrow}}
        state = False

        toolButtonName = toolButton.objectName()
        oVar = toolButtonName + 'OptionVar'

        if cmds.optionVar(exists=oVar):
            state = cmds.optionVar(query=oVar)

        # print('Enter {0}:{1}'.format(oVar, cmds.optionVar(query=oVar)))

        frame.setVisible(not state)
        toolButton.setArrowType(mapArrow[direction][not state])
        cmds.optionVar(iv=(oVar, not state))
        # print('Exit {0}:{1}'.format(oVar, cmds.optionVar(query=oVar)))

    def tabChangedCallback(self, tabWidget, tabIdx):
        '''
        callback to store the current tab
        '''
        self.setTabWidgetIndex(tabWidget, tabIdx)

    def lineEditTextChangedCallback(self, lineEdit, text):
        '''
        Generic callback to catch text changed in the lineEdit
        '''
        lineEditName = lineEdit.objectName()
        oVar = lineEditName + 'OptionVar'
        cmds.optionVar(sv=(oVar, text))

    def comboBoxIndexChangedCallback(self, comboBox, index):
        '''
        '''
        comboBoxName = comboBox.objectName()
        oVar = comboBoxName + 'OptionVar'
        cmds.optionVar(iv=(oVar, index))

    def sliderValueChangeCallback(self, slider, value):
        '''
        Generic callback for a slider
        '''
        sliderName = slider.objectName()
        oVar = sliderName + 'OptionVar'
        cmds.optionVar(iv=(oVar, value))

    def doubleSpinValueChangeCallback(self, doubleSpinBox, value):
        '''
        '''
        doubleSpinBoxName = doubleSpinBox.objectName()
        oVar = doubleSpinBoxName + 'OptionVar'
        cmds.optionVar(fv=(oVar, value))

    def spinValueChangeCallback(self, spinBox, value):
        '''
        '''
        spinBoxName = spinBox.objectName()
        oVar = spinBoxName + 'OptionVar'
        cmds.optionVar(fv=(oVar, value))
    # =======================================================================
    # QRadioButton callbacks
    # =======================================================================

    def radioButtonToggledCallback(self, radioButton, state):
        '''
        Generic callback to retreive a checkBox status and save it in an optionVar
        '''
        radioButtonName = radioButton.objectName()
        oVar = radioButtonName + 'OptionVar'

        if state:
            cmds.optionVar(iv=(oVar, True))
        else:
            cmds.optionVar(iv=(oVar, False))

    # =======================================================================
    # QCheckBox callbacks
    # =======================================================================

    def checkBoxStateChangedCallback(self, checkBox, state):
        '''
        Generic callback to retreive a checkBox status and save it in an optionVar
        '''
        checkBoxName = checkBox.objectName()
        oVar = checkBoxName + 'OptionVar'

        if 2 == state:
            cmds.optionVar(iv=(oVar, True))
        else:
            cmds.optionVar(iv=(oVar, False))

    # =======================================================================
    # QGroupBox callbacks
    # =======================================================================
    def groupBoxClickedCallback(self, groupBox):
        """
        callback to store the state of the groupBox
        :param groupBox: The groupBox
        """
        if isinstance(groupBox, QGroupBox):
            if groupBox.isCheckable():
                isChecked = groupBox.isChecked()
                oVar = groupBox.objectName() + 'OptionVar'
                cmds.optionVar(iv=(oVar, isChecked))

    def restoreGroupBoxCheckCallback(self, groupBox, defaultCheck):
        """
        Restore the check state of a QGroupBox
        :param groupBox: The QGroupBox
        :param defaultCheck: The default value if no ov exist
        """
        oVar = groupBox.objectName() + 'OptionVar'
        if cmds.optionVar(oVar, exists=True):
            defaultCheck = cmds.optionVar(query=oVar)

        groupBox.setChecked(defaultCheck)

    # =======================================================================
    # QButtonGroup callbacks
    # =======================================================================
    def buttonGroupClickedCallback(self, buttonGroup, checkedButton):
        '''
        Generic callback to store the state of the button checked in a button group
        '''
        buttonGroupName = buttonGroup.objectName()
        oVar = buttonGroupName + 'OptionVar'
        checkedId = buttonGroup.checkedId()
        cmds.optionVar(iv=(oVar, checkedId))

    def restoreButtonGroupCheck(self, buttonGroup, defaultIdChecked):
        '''
        Generic callback to restore the state of the button checked in a button group
        '''
        buttonGroupName = buttonGroup.objectName()
        oVar = buttonGroupName + 'OptionVar'
        idChecked = defaultIdChecked
        if cmds.optionVar(exists=oVar):
            idChecked = cmds.optionVar(query=oVar)

        button = buttonGroup.button(idChecked)
        button.setChecked(True)
        button.click()

    # =======================================================================
    # QListWidget functions
    # =======================================================================
    def isItemInListWidget(self, listWidget, item):
        """
        Check if a string is already in the list
        :param listWidget: The listWidget
        :param item: The string to search
        """
        found = listWidget.findItems(item, Qt.MatchExactly)
        if found:
            return True
        else:
            return False

    def addItemsToListWidget(self, listWidget, items, allowDuplicates=True):
        """
        Generic callback to add elements to a list widget
        :param listWidget: The QListWidget
        :param items: A list of string 
        :param allowDuplicates: If the list can have duplicates
        """
        for item in items:
            if not self.isItemInListWidget(listWidget, item) or allowDuplicates:
                listWidget.addItem(item)

    def removeItemsFromListWidget(self, listWidget, items):
        """
        Generic callback to remove items from a listWidget
        :param listWidget: The listWidget
        :param items: The list QListWidgetItem
        """
        for item in items:
            if self.isItemInListWidget(listWidget, item.text()):
                itemIndex = listWidget.indexFromItem(item)
                listWidget.takeItem(itemIndex.row())

    def getItemsFromListWidget(self, listWidget):
        """
        Retreive all the string in the listWidget
        :param listWidget: The listWidget
        """
        count = listWidget.count()
        return [listWidget.item(i).text() for i in xrange(count)]

    def clearListWidgetSelection(self, listWidget):
        for i in xrange(listWidget.count()):
            item = listWidget.item(i)
            item.setSelected(False)

    def filterListWidget(self, listWidget, pattern, verbose=False):
        """
        Allows to filter by name the items
        :param QListWidget listWidget: The list to filter
        :param str pattern: the shell style pattern to find
        :return: The filtered item or None
        :rtype: list or None
        """
        toShow = []
        if not len(pattern):
            pattern = '*'

        if verbose:
            print 'Filtering on: ', pattern

        for i in xrange(listWidget.count()):
            item = listWidget.item(i)
            text = item.text()
            if fnmatch.fnmatch(text, pattern):
                toShow.append(item)
                if verbose:
                    print '\tUnFiltered: ', text
                item.setHidden(False)
            else:
                if verbose:
                    print '\tFiltered: ', text
                item.setHidden(True)

        return toShow

    # ===========================================================================

    def resetToDefault(self, widget):
        """
        A generic function to reset a widget with default value attr available
        :param widget:
        """
        if hasattr(widget, 'default'):
            if isinstance(widget, QAbstractSpinBox):
                widget.setValue(widget.default)
            elif isinstance(widget, QAbstractButton):
                widget.setChecked(widget.default)

    # =======================================================================
    # QTreeWidget functions
    # =======================================================================
    def collapseAllChildren(self, treeWidgetItem):
        """Collapse all children under treeWidgetItem
        :param QTreeWidgetItem treeWidgetItem: the treeWidgetItem
        """
        itemDescendent = self.listRelativesItems(treeWidgetItem, ad=True)
        for item in itemDescendent:
            item.setExpanded(False)

    def expandAllChildren(self, treeWidgetItem):
        """Expand all children under treeWidgetItem
        :param QTreeWidgetItem treeWidgetItem: the treeWidgetItem
        """
        itemDescendent = self.listRelativesItems(treeWidgetItem, ad=True)
        for item in itemDescendent:
            item.setExpanded(True)

    def keyCollapseItemHierarchy(self, treeWidgetItem):
        """Maya like hierarchy shift modifiers.
        If SHIFT is pressed during collapsing an item, collapses all sub item too.
        :param QTreeWidgetItem treeWidgetItem: the treeWidgetItem
        """
        if QApplication.keyboardModifiers() == Qt.ShiftModifier:
            self.collapseAllChildren(treeWidgetItem)

    def keyExpandItemHierarchy(self, treeWidgetItem):
        """Maya like hierarchy shift modifiers.
        If SHIFT is pressed during expanding an item, expands all sub item too.
        :param QTreeWidgetItem treeWidgetItem: the treeWidgetItem
        """
        if QApplication.keyboardModifiers() == Qt.ShiftModifier:
            self.expandAllChildren(treeWidgetItem)

    def storeTreeWidgetExpandAndSelectedState(self, treeWidget):
        """Store the expand and selected state of the QTreeWidgetItem of a QTreeWidget
        :param QTreeWidget treeWidget: The treeWidget to store
        :rtype: tuple(dict, dict)
        """
        it = QTreeWidgetItemIterator(treeWidget)
        expandState = {}
        selectedState = {}
        while it.value():
            item = it.value()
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

        return (expandState, selectedState)

    def restoreTreeWidgetExpandAndSelectedState(self, treeWidget, states):
        """Store the expand and selected state of the QTreeWidgetItem of a QTreeWidget
        :param QTreeWidget treeWidget: The treeWidget to store
        :param tuple(dict, dict) states: The states
        """
        it = QTreeWidgetItemIterator(treeWidget)
        expandState = states[0]
        selectedState = states[1]
        while it.value():
            item = it.value()
            text = None
            for j in xrange(item.columnCount()):
                text = item.text(j)
                if text:
                    break
            item.setExpanded(expandState.get(text, False))
            item.setSelected(selectedState.get(text, False))

            it.next()

    def highlightParentCallback(self, treeWidget):
        '''
        '''
        treeWidget.blockSignals(True)  # Block the signal to avoid looping by calling callbacks
        self.resetItemsTextColor(self)
        selectedItems = self.selectedItems()
        if selectedItems:
            palette = treeWidget.palette()
            brush = palette.highlightedText()
            color = brush.color()
            for widgetItem in selectedItems:
                allParentItems = self.listRelativesItems(widgetItem, ap=True)
                if allParentItems:
                    for parentItem in allParentItems:
                        if not parentItem.isSelected():
                            parentItem.setForeground(0, color)
        treeWidget.blockSignals(False)  # Restore the signals

    def isTreeWidgetItemInList(self, treeWidgetItem, treeWidgetItemList):
        """Test if a treeWidgetItem is in a list
        :param QTreewidgetItem treeWidgetItem: The treeWidgetItem to text
        :param list treeWidgetItemList: The list
        :rtype: Boolean
        """
        if isinstance(treeWidgetItem, QTreeWidgetItem):
            return id(treeWidgetItem) in [id(item) for item in treeWidgetItemList]
        else:
            return False

    def filterTreeWidget(self, treeWidget, pattern, verbose=False):
        """Allows to filter by name the cg group item
        :param QTreeWidget treeWidget: The tree to filter
        :param str pattern: the shell style pattern to find
        :return: The filtered item or None
        :rtype: list or None
        """
        if not len(pattern):
            pattern = '*'

        if verbose:
            print 'Filtering on: ', pattern

        it = QTreeWidgetItemIterator(treeWidget)
        toShow = []
        while it.value():
            item = it.value()
            item.setHidden(False)
            text = item.text(0)
            if fnmatch.fnmatch(text, pattern):
                toShow.append(item)
                if verbose:
                    print '\tFiltered: ', text
            else:
                item.setHidden(True)

            it.next()

        for item in toShow:
            allParentItems = self.listRelativesItems(item, ap=True)
            for parentItem in allParentItems:
                if parentItem.isHidden():
                    parentItem.setHidden(False)

        return toShow

    def treeWidgetAllItems(self, treeWidget):
        '''
        Get all the item in a QTreeWidget
        '''
        items = []
        it = QTreeWidgetItemIterator(treeWidget)
        while it.value():
            items.append(it.value())
            it.next()

        return items

    def resetItemsBackGroundColor(self, treeWidget):
        """Reset the items background color to the background color of the palette
        :param QTreeWidget treeWidget: the treeWidget
        """
        palette = treeWidget.palette()
        backgroundColor = palette.base().color()
        it = QTreeWidgetItemIterator(treeWidget)
        while it.value():
            item = it.value()
            count = item.columnCount()
            for column in range(count):
                item.setBackground(column, backgroundColor)

            it.next()

    def resetItemsTextColor(self, treeWidget):
        """Reset the items text color to the text color of the palette
        :param QTreeWidget treeWidget: the treeWidget
        """
        palette = treeWidget.palette()
        foregroundColor = palette.text().color()
        it = QTreeWidgetItemIterator(treeWidget)
        while it.value():
            item = it.value()
            count = item.columnCount()
            for column in range(count):
                item.setForeground(column, foregroundColor)

            it.next()

    def treeWidgetSearchItems(self, searchString, treeWidget, column=0):
        '''
        Get all the item in a QTreeWidget with text searchString
        '''
        items = []
        if not isinstance(searchString, basestring):
            raise ValueError('[treeWidgetSearchItems] Invalid search string')

        if not isinstance(treeWidget, QTreeWidget):
            raise ValueError('[treeWidgetSearchItems] Invalid QTreeWidget')

        # print '\ttreeWidgetSearchItems', searchString
        it = QTreeWidgetItemIterator(treeWidget)
        while it.value():
            item = it.value()
            text = item.text(column)
            # print '\t\t>>item: ', item, 'text: ', text,
            if searchString in text:
                items.append(item)
                # print 'FOUND!',
            # print ''
            it.next()

        return items

    def treeWidgetUnselectAllItems(self, treeWidget):
        '''
        Unselect all the item in a QTreeWidget
        '''
        it = QTreeWidgetItemIterator(treeWidget)
        while it.value():
            item = it.value()
            if item.isSelected():
                treeWidget.setItemSelected(item, False)

            it.next()

    def itemBranchRoot(self, treeWidgetItem):
        """Navigate up the branch until a parent with more than 2 children is found (the branch Y root)
        :param QTreeWidgetItem treeWidgetItem: The QTreeWidgetItem where the search begin
        :return QTreeWidgetItem
        """
        branchRoot = None
        if isinstance(treeWidgetItem, QTreeWidgetItem):
            parentItem = treeWidgetItem.parent()
            if isinstance(parentItem, QTreeWidgetItem):
                count = parentItem.childCount()
                if count > 1:
                    branchRoot = parentItem
                else:
                    branchRoot = self.itemBranchRoot(parentItem)
            else:
                branchRoot = treeWidgetItem

        return branchRoot

    def listRelativesItems(self, treeWidgetItem, **kwargs):
        """List all the relatives of a treeWidgetItem
        :param boolean children/c        : children of cg
        :param boolean parent/p          : parent of cg
        :param boolean allParents/ap     : all parents of cg
        :param boolean allDescendants/ad : all descendants of cg
        :param boolean siblings/s        : siblings of cg
        :param int column/col            : return the text at this colum and not the QTreeWidgetItem
        :rtype: list QTreeWidgetItem      : the relatives items
        """
        result = None

        if not isinstance(treeWidgetItem, QTreeWidgetItem):
            return result

        validsArgs = ['children', 'c', 'parent', 'p', 'allParents', 'ap', 'allDescendants', 'ad', 'siblings', 's', 'column', 'col']
        for arg, value in kwargs.iteritems():
            if arg not in validsArgs:
                raise ValueError('[listRelativesItems] Invalid argument/value {0} {1}'.format(arg, value))
                return result

        if 'children' in kwargs or 'c' in kwargs:
            if kwargs.get('children') or kwargs.get('c'):
                result = []
                childCount = treeWidgetItem.childCount()
                for index in xrange(childCount):
                    child = treeWidgetItem.child(index)
                    result.append(child)
        elif 'parent' in kwargs or 'p' in kwargs:
            if kwargs.get('parent') or kwargs.get('p'):
                result = []
                parent = treeWidgetItem.parent()
                if parent:
                    result.append(parent)
        elif 'siblings' in kwargs or 's' in kwargs:
            if kwargs.get('siblings') or kwargs.get('s'):
                result = []
                parents = self.listRelativesItems(treeWidgetItem, parent=True) or []
                if parents:
                    children = self.listRelativesItems(parents[0], children=True) or []
                    for child in children:
                        if child is not treeWidgetItem:
                            result.append(child)
                else:  # All the treeWidget without parents are a sibling
                    treeWidget = treeWidgetItem.treeWidget()
                    topLevelItemCount = treeWidget.topLevelItemCount()
                    for index in xrange(topLevelItemCount):
                        item = treeWidget.topLevelItem(index)
                        if item is not treeWidgetItem:
                            result.append(item)
        elif 'allParents' in kwargs or 'ap' in kwargs:
            if kwargs.get('allParents') or kwargs.get('ap'):
                result = []
                parents = self.listRelativesItems(treeWidgetItem, parent=True) or []
                for parent in parents:
                    result.append(parent)
                    result += self.listRelativesItems(parent, ap=True)
        elif 'allDescendants' in kwargs or 'ad' in kwargs:
            if kwargs.get('allDescendants') or kwargs.get('ad'):
                result = []
                children = self.listRelativesItems(treeWidgetItem, children=True) or []
                for child in children:
                    result.append(child)
                    result += self.listRelativesItems(child, ad=True)

        if 'column' in kwargs or 'col' in kwargs:
            defaultColumn = 0
            column = kwargs.get('column', kwargs.get('col', defaultColumn))
            if column < defaultColumn:
                column = 0
            text = []
            for item in result:
                if column >= item.columnCount():
                    column = item.columnCount() - 1

                text.append(item.text(column))

            return text

        return result

    # ==========================================================================
    # Splitter Widget functions
    # ==========================================================================

    def splitterMovedCallBack(self, splitter, pos, index):
        """Callback to store the position of a splitter each time it is moved
        :param QSplitter splitter: the PySide spliter widget
        :param PySide.QtCore.int pos: The position of the splitter
        :param  PySide.QtCore.int index: The index of the splitter widget
        """
        splitterName = splitter.objectName()
        # print('splitter {0} moved:{1}, {2}'.format(splitterName, pos, index))
        oVar = splitterName + 'Size'
        if cmds.optionVar(exists=oVar):
            cmds.optionVar(remove=oVar)
        sizes = splitter.sizes()
        for s in sizes:
            cmds.optionVar(iva=(oVar, s))

    def restoreSplitterPos(self, splitter):
        """Restore from an optionVar a saved position for the splitter,
        if the optionVar does not exist, the splitter handle will be postitionned at half the width of the splitter widget
        :param QSplitter splitte: The PySide splitter widget
        """
        if isinstance(splitter, QSplitter):
            splitterName = splitter.objectName()
            oVar = splitterName + 'Size'
            if cmds.optionVar(exists=oVar):
                sizes = cmds.optionVar(query=oVar)
                splitter.setSizes(sizes)

    # ==========================================================================
    # QAction functions
    # ==========================================================================

    def saveActionCheckState(self, action=None):
        """Save in an optionVar the check state of a checkable action
        :param Action action: the action state to save
        """
        if isinstance(action, QAction):
            if action.isCheckable():
                oVar = action.objectName() + 'OptionVar'
                cmds.optionVar(iv=(oVar, action.isChecked()))
                # print 'saving oVar: ', oVar

    def restoreActionCheckState(self, action=None, default=True):
        """Restore from an optionVar the check state of a checkable action
        :param Action action: the action state to save
        """
        if isinstance(action, QAction):
            if action.isCheckable():
                oVar = action.objectName() + 'OptionVar'
                if cmds.optionVar(exists=oVar):
                    default = cmds.optionVar(query=oVar)
                    # print 'restoring oVar: ', oVar
                action.setChecked(default)

    def chooseFileCallback(self, lineEdit, fileFilter, caption, fileMode=1):
        '''
        Generic callback to choose a file, file a lineEdit with the filename and store it in an optionVar
        '''
        filename = ''
        folder = ''

        lineEditName = self.retreiveAttributeSID(lineEdit)
        oVar = lineEditName + 'OptionVar'

        if cmds.optionVar(exists=oVar):
            filename = cmds.optionVar(query=oVar)
            folder = path.dirname(filename)
        else:
            folder = cmds.internalVar(userWorkspaceDir=True)

        filenames = cmds.fileDialog2(caption=caption, startingDirectory=folder, fileFilter=fileFilter, fileMode=fileMode, dialogStyle=2, okCaption=caption)
        if filenames:
            filename = filenames[0]
            lineEdit.setText(filename)
            cmds.optionVar(stringValue=(oVar, filename))


class DockWidget(QDockWidget, QtUtils):
    """Class to handle the creation of Docked widget
    """
    def __init__(self, parent=None, **params):
        '''
        '''
        self.parent = parent or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QDockWidget.__init__(self, parent)
        self.dockWidgetContents = QWidget()
        self.horizontalLayout = QVBoxLayout(self.dockWidgetContents)
        self.setWidget(self.dockWidgetContents)

        self.validDockingAreas = {0: Qt.NoDockWidgetArea, 1: Qt.LeftDockWidgetArea, 2: Qt.RightDockWidgetArea, 4: Qt.TopDockWidgetArea, 8: Qt.BottomDockWidgetArea, 15: Qt.AllDockWidgetAreas}
        self.locationToDockingArea = {'NoDockWidgetArea': Qt.NoDockWidgetArea, 'LeftDockWidgetArea': Qt.LeftDockWidgetArea, 'RightDockWidgetArea': Qt.RightDockWidgetArea, 'TopDockWidgetArea': Qt.TopDockWidgetArea, 'BottomDockWidgetArea': Qt.BottomDockWidgetArea, 'AllDockWidgetAreas': Qt.AllDockWidgetAreas}

        self.icon = QIcon()
        self.raw = None
        self.params = params
        self.dockingLocation = 1
        self.percentOfParentSize = 0.3

        self.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)

        self.dockLocationChanged.connect(self.locationChangedCallback)
        self.topLevelChanged.connect(self.setDockWidgetfloating)
        self.topLevelChanged.connect(self.onFloatingChanged)

    def moveEvent(self, *args, **kwargs):
        # print args
        event = args[0]
        # print type(event)
        if isinstance(event, QMoveEvent):
            # oldPos = event.oldPos()
            # pos = event.pos()
            frameGeo = self.frameGeometry()
            pos = QPoint(frameGeo.x(), frameGeo.y())
            # print oldPos, pos
            self.storeDockWidgetPosition(pos)
        return QDockWidget.moveEvent(self, *args, **kwargs)

    def resizeEvent(self, *args, **kwargs):
        # print args
        event = args[0]
        # print type(event)
        if isinstance(event, QResizeEvent):
            size = event.size()
            # print size.width(), size.height()
            self.storeDockWidgetSize(size)
        return QDockWidget.resizeEvent(self, *args, **kwargs)

    def addWidget(self, widget):
        '''
        '''
        self.horizontalLayout.addWidget(widget)
        self.setWindowTitle(widget.windowTitle())
        self.icon = widget.windowIcon()
        self.raw = widget
        self.dockingLocation = self.getDockingLocation()
        if 'area' in self.params:
            dockingLocationName = self.params.get("area")
            if dockingLocationName in self.locationToDockingArea:
                self.dockingLocation = self.locationToDockingArea[dockingLocationName]  # No need to convert to Qt constants
                # self.parent.addDockWidget(self.dockingLocation, self)
                self.dockWidget(self.dockingLocation)
            else:
                # self.parent.addDockWidget(self.validDockingAreas[self.dockingLocation], self)
                self.dockWidget(self.validDockingAreas[self.dockingLocation])
        else:
            # self.parent.addDockWidget(self.validDockingAreas[self.dockingLocation], self)  # We retreive the value of the ovar and transform it to the matching Qt constant
            self.dockWidget(self.validDockingAreas[self.dockingLocation])

        floating = self.params.get("floating", self.getDockWidgetfloating())
        # print 'Floating: ', floating, type(floating)
        self.setFloating(floating)
        self.setWindowFlags(self.windowFlags() | Qt.Widget)

        geometry = self.getGeometry(self.percentOfParentSize)

        posX = geometry[0]
        posY = geometry[1]
        sizeH = geometry[2]
        sizeV = geometry[3]

        reset = self.params.get("reset", False)
        # print 'Reset: ', reset
        if not reset:
            storedPosition = self.getDockWidgetPosition()
            if storedPosition is None:
                posX = self.params.get("positionX", posX)  # Read an eventual keyword argument for position X else use the automatically calc one
                posY = self.params.get("positionY", posY)  # Read an eventual keyword argument for position Y else use the automatically calc one
            else:
                posX = storedPosition.x()
                posY = storedPosition.y()

            storedSize = self.getDockWidgetSize()
            if storedSize is None:
                sizeH = self.params.get("sizeH", sizeH)
                sizeV = self.params.get("sizeV", sizeH)
            else:
                sizeH = storedSize.width()
                sizeV = storedSize.height()

        self.move(posX, posY)
        self.resize(sizeH, sizeV)

        # print 'DockWidget pos: ', self.pos()
        # print 'DockWidget size: ', self.size()

    def getGeometry(self, percentOfParentSize=.3):
        """Get the geometry of the window based on its parent
        """
        geoParent = self.parent.geometry()
        sizeH = int(geoParent.width() * percentOfParentSize)
        sizeV = int(geoParent.height() * percentOfParentSize)
        geoWidget = self.geometry()
        centerParent = geoParent.center()
        centerWidget = geoWidget.center()
        vX = centerParent.x() - centerWidget.x()
        vY = centerParent.y() - centerWidget.y()
        posX = geoWidget.x() + vX
        posY = geoWidget.y() + vY

        return (posX, posY, sizeH, sizeV)

    def dockWidget(self, dockingLocation):
        '''
        '''
        for x in self.parent.findChildren(QDockWidget):
            if not x.isFloating():
                if self.parent.dockWidgetArea(x) == dockingLocation:
                    self.parent.tabifyDockWidget(x, self)
                    break
        else:
            self.parent.addDockWidget(dockingLocation, self)

    def getWidgetName(self):
        '''
        Retreive the name of the widget store in the raw variable
        '''
        widgetName = self.raw.__class__.__name__
        return widgetName

    def closeEvent(self, *args):
        '''
        Capture the close event of the QMainWindow
        '''
        self.raw.closeEvent(*args)

    def onFloatingChanged(self, floating):
        if floating:
            self.setWindowFlags(Qt.Window)
            if not self.icon.isNull():
                self.setWindowIcon(self.icon)

            geometry = self.getGeometry(self.percentOfParentSize)
            posX = geometry[0]
            posY = geometry[1]
            sizeH = geometry[2]
            sizeV = geometry[3]

            storedPosition = self.getDockWidgetPosition()
            if storedPosition is not None:
                posX = storedPosition.x()
                posY = storedPosition.y()

            storedSize = self.getDockWidgetSize()
            if storedSize is not None:
                sizeH = storedSize.width()
                sizeV = storedSize.height()

            self.move(posX, posY)
            self.resize(sizeH, sizeV)

            self.setVisible(True)
        else:
            self.setWindowFlags(Qt.Widget)
            self.setVisible(True)

    def locationChangedCallback(self, dockingLocation):
        '''
        Callback that will save the docking area of the widget in an optionVar
        '''

        dockWidgetName = self.getWidgetName()
        oVarLoc = dockWidgetName + 'DockingLocationOptionVar'
        cmds.optionVar(iv=(oVarLoc, int(dockingLocation)))
        self.dockingLocation = dockingLocation

    def getDockingLocation(self):
        '''
        '''
        dockingLocation = int(Qt.LeftDockWidgetArea)
        dockWidgetName = self.getWidgetName()
        oVar = dockWidgetName + 'DockingLocationOptionVar'
        if cmds.optionVar(exists=oVar):
            dockingLocation = cmds.optionVar(query=oVar)

        return dockingLocation

    def setDockWidgetfloating(self, floatingState):
        '''
        Set the optionVar windowed or docked
        '''
        dockWidgetName = self.getWidgetName()
        oVarIsWindow = dockWidgetName + 'IsWindowOptionVar'
        cmds.optionVar(iv=(oVarIsWindow, floatingState))

    def getDockWidgetfloating(self):
        '''
        Get the optionVar windowed or docked
        '''
        floatingState = True
        dockWidgetName = self.getWidgetName()
        oVarIsWindow = dockWidgetName + 'IsWindowOptionVar'
        if cmds.optionVar(exists=oVarIsWindow):
            floatingState = cmds.optionVar(query=oVarIsWindow)

        return floatingState

    def storeDockWidgetPosition(self, point):
        '''
        Store the optionVar for the pos
        '''
        if isinstance(point, QPoint):
            dockWidgetName = self.objectName()
            oVarPos = dockWidgetName + 'WidgetPos'
            if cmds.optionVar(exists=oVarPos):
                cmds.optionVar(remove=oVarPos)

            cmds.optionVar(floatValueAppend=(oVarPos, point.x()))
            cmds.optionVar(floatValueAppend=(oVarPos, point.y()))
            # print oVarPos, point.x(), point.y()

    def getDockWidgetPosition(self):
        '''
        get the stored position for the dockWidget
        '''
        dockWidgetName = self.objectName()
        oVarPos = dockWidgetName + 'WidgetPos'
        if cmds.optionVar(exists=oVarPos):
            position = cmds.optionVar(query=oVarPos)
            # print oVarPos, position
            return QPoint(position[0], position[1])
        else:
            return None

    def storeDockWidgetSize(self, size):
        '''
        Store the optionVar for the size of the widget
        '''
        if isinstance(size, QSize):
            dockWidgetName = self.objectName()
            oVarSize = dockWidgetName + 'WidgetSize'
            # print oVarSize, size.width(), size.height()
            if cmds.optionVar(exists=oVarSize):
                cmds.optionVar(remove=oVarSize)

            cmds.optionVar(floatValueAppend=(oVarSize, size.width()))
            cmds.optionVar(floatValueAppend=(oVarSize, size.height()))

    def getDockWidgetSize(self):
        '''
        get the stored size for the dockWidget
        '''
        dockWidgetName = self.objectName()
        oVarSize = dockWidgetName + 'WidgetSize'
        if cmds.optionVar(exists=oVarSize):
            size = cmds.optionVar(query=oVarSize)
            # print oVarSize, size
            return QSize(size[0], size[1])
        else:
            return None

# Externalized callback to be shared between the classes
#


def selectNodeCallback(lineEdit, attr, obj):
    """
    Callback to store the control
    :param QLineEdit lineEditHandle: the QLineEdit to store the node name
    :param attr: the attribute to set
    :param obj: the class
    """
    selection = cmds.ls(sl=True) or []
    if selection and isinstance(lineEdit, QLineEdit):
        ctrl = attributeLib.nodeFromPlug(selection[-1])
        if isinstance(lineEdit, QLineEdit):
            lineEdit.setText(ctrl)
            if obj:
                if hasattr(obj, attr):
                    setattr(obj, attr, ctrl)


def selectComponentCallback(lineEdit, nodeAttr, componentListAttr, obj):
    """
    Callback to store the control
    :param QLineEdit lineEditHandle: the QLineEdit to store the transform/shape name
    :param nodeAttr: the attribute that store the node name to set
    :param componentListAttr: the attribute that store the componentList
    :param obj: the class
    """
    node = ''
    pointList = cmds.filterExpand(ex=True, sm=[31, 28, 36, 47, 46]) or []
    if pointList:
        node = attributeLib.nodeFromPlug(pointList[-1])
        if obj:
            if hasattr(obj, nodeAttr):
                setattr(obj, nodeAttr, node)
                if hasattr(obj, componentListAttr):
                    componentList = []
                    for point in pointList:
                        if attributeLib.nodeFromPlug(point) == node:
                            componentList.append(point)

                    setattr(obj, componentListAttr, tuple(componentList))

    else:
        selection = cmds.ls(sl=True) or []
        if selection:
            node = selection[-1]

    if isinstance(lineEdit, QLineEdit):
        lineEdit.setText(node)


def groupBoxClickedCallback(groupBox, attr, obj):
    """
    callback to store the state of the groupBox
    :param groupBox: The groupBox
    :param attr: the attribute to set
    :param obj: the class
    """
    if isinstance(groupBox, QGroupBox):
        if obj:
            if hasattr(obj, attr):
                isChecked = groupBox.isChecked()
                setattr(obj, attr, isChecked)


def buttonGroupClickedCallback(buttonGroup, attr, obj, *args):
    """
    Callback called each time a buttonGroup is clicked
    :param buttonGroup: The QButtonGroup
    :param attr: the attribute to set
    :param obj: the class
    """
    if isinstance(buttonGroup, QButtonGroup):
        if obj:
            if hasattr(obj, attr):
                setattr(obj, attr, buttonGroup.checkedButton().text())


def checkBoxStateChangedCallback(checkBox, attr, obj, *args):
    """
    Callback called each time a checkBox state is changed
    :param checkBox: The QCheckBox
    :param attr: the attribute to set
    :param obj: the class
    """
    if isinstance(checkBox, QCheckBox):
        if obj:
            if hasattr(obj, attr):
                checked = checkBox.isChecked()
                setattr(obj, attr, checked)


def lineEditTextChangedCallback(lineEdit, attr, obj, *args):
    """
    Call each time a text is changed in a lineEdit
    :param lineEdit: QLineedit
    :param attr: the attribute to set
    :param obj: the class
    """
    if isinstance(lineEdit, QLineEdit):
        if obj:
            if hasattr(obj, attr):
                text = lineEdit.text()
                setattr(obj, attr, text)


def lineEditTextEditedCallback(lineEdit, attr, obj, *args):
    """
    Call each time a text has been edit in the lineEdit
    :param lineEdit: QLineEdit
    :param attr: the attribute to set
    :param obj: the class
    """
    if isinstance(lineEdit, QLineEdit):
        if obj:
            if hasattr(obj, attr):
                text = lineEdit.text()
                setattr(obj, attr, text)


def lineEditReturnPressedCallback(lineEdit, attr, obj, *args):
    """
    Call each time a text has been validated in the lineEdit
    :param lineEdit: QLineEdit
    :param attr: the attribute to set
    :param obj: the class
    """
    if isinstance(lineEdit, QLineEdit):
        if obj:
            if hasattr(obj, attr):
                text = lineEdit.text()
                setattr(obj, attr, text)


def lineEditEditingFinishedCallback(lineEdit, attr, obj, *args):
    """
    Call each time the editing of the text is finished in the lineEdit
    :param lineEdit: QLineEdit
    :param attr: the attribute to set
    :param obj: the class
    """
    if isinstance(lineEdit, QLineEdit):
        if obj:
            if hasattr(obj, attr):
                text = lineEdit.text()
                setattr(obj, attr, text)


def doubleSpinBoxValueChangedCallback(doubleSpinBox, attr, obj, *args):
    """
    Call each time a doubleSpinBox value is changed
    :param lineEdit: QDoubleSpinBox
    :param attr: the attribute to set
    :param obj: the class
    """
    if isinstance(doubleSpinBox, QDoubleSpinBox):
        if obj:
            if hasattr(obj, attr):
                value = doubleSpinBox.value()
                setattr(obj, attr, value)


def spinBoxValueChangedCallback(spinBox, attr, obj, *args):
    """
    Call each time a spinBox value is changed
    :param lineEdit: QSpinBox
    :param attr: the attribute to set
    :param obj: the class
    """
    if isinstance(spinBox, QSpinBox):
        if obj:
            if hasattr(obj, attr):
                value = spinBox.value()
                setattr(obj, attr, value)


def chooseFileCallback(lineEdit, fileFilter, caption, okCaption, attr, obj, fileMode=1):
    '''
    Generic callback to choose a file, fill a lineEdit with the filename
    '''
    filename = ''
    folder = ''
    if isinstance(lineEdit, QLineEdit):
        if obj:
            if hasattr(obj, attr):
                oVar = lineEdit.objectName() + 'OptionVar'
                if cmds.optionVar(exists=oVar):
                    folder = cmds.optionVar(query=oVar)
                else:
                    filename = lineEdit.text()
                    if path.isfile(filename):
                        folder = path.dirname(filename)
                    else:
                        folder = cmds.internalVar(userWorkspaceDir=True)

                filenames = cmds.fileDialog2(caption=caption, startingDirectory=folder, fileFilter=fileFilter, fileMode=fileMode, dialogStyle=2, okCaption=okCaption)
                if filenames:
                    filename = filenames[0]
                    setattr(obj, attr, filename)
                    lineEdit.setText(filename)
                    folder = path.dirname(filename)
                    cmds.optionVar(sv=(oVar, folder))


def comboBoxIndexChangedCallback(comboBox, attr, obj, *args):
    """
    Generic callback used to retreive the value of the comboBox and fill an attr in the calling class
    :param comboBox: The QComboBox
    :param attr: The attribute to fill in the class
    :param obj: The class
    """
    if isinstance(comboBox, QComboBox):
        if obj:
            if hasattr(obj, attr):
                currentText = comboBox.currentText()
                setattr(obj, attr, currentText)


def actionGroupCheckedAction(actionGroup, attr, obj, *args):
    """
    Callback called each time an actionGroup is checked
    :param buttonGroup: The QButtonGroup
    :param attr: the attribute to set
    :param obj: the class
    """
    if isinstance(actionGroup, QActionGroup):
        if obj:
            if hasattr(obj, attr):
                setattr(obj, attr, actionGroup.checkedAction().text())


