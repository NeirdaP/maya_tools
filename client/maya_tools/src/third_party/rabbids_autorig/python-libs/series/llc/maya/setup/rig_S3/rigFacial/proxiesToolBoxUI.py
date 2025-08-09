# -*- coding: utf-8 -*-
'''
Created on 12 mai 2016

@author: ogeorges

Module to handle the creation of proxies for a skinned object
'''
from functools import partial
from maya import cmds
from maya.OpenMayaUI import MQtUtil
from maya.api.OpenMaya import MGlobal
from os import path

from uas.common.ui.qt_abstraction import Qt, QCoreApplication
from uas.common.ui.qt_abstraction import QWidget, QMainWindow, QListWidgetItem, QListWidget, \
    QHBoxLayout, QLabel, QSlider, QSpinBox, QPixmap
import shiboken2 as shiboken

import fnmatch as fnmatch
from foundations import dagLib, typeLib, attributeLib, nameLib
from foundations.decorators import undoable
from foundations.guiLib import QtUtils, Ressources
from series.llc.maya.setup.rig_S3.rigFacial.proxiesToolBox import Ui_ProxiesTools
from series.llc.maya.setup.rig_S3.rigFacial.tools import proxyTool


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2016 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


# ===============================================================================
# directory = r'D:/workspace/LLCProductionDev/Maya/Scripts/common/rigFacial/'
# import pysideuic
# import os.path as path
# pysideuic.compileUi(open(path.join(directory, "ui/proxiesToolBox.ui")), open(path.join(directory, "proxiesToolBox.py"), 'w'))
# ===============================================================================


class ProxyItem(QWidget, QtUtils):
    def __init__(self, parent=None):
        super(ProxyItem, self).__init__(parent)
        self.horizontalLayout = QHBoxLayout()

        self.icon = QLabel()
        self.icon.setMaximumWidth(16)
        self.icon.setMaximumHeight(16)

        self.label = QLabel()
        self.label.setMinimumWidth(150)
        self.label.setMaximumWidth(150)

        self.slider = QSlider()
        self.slider.setOrientation(Qt.Horizontal)
        self.slider.setRange(0, 100)
        self.slider.setFocusPolicy(Qt.StrongFocus)

        self.slider.installEventFilter(self)

        self.spinBox = QSpinBox()
        self.spinBox.setButtonSymbols(QSpinBox.NoButtons)
        self.spinBox.setPrefix('Reduce poly:')
        self.spinBox.setSuffix('%')
        self.spinBox.setFocusPolicy(Qt.StrongFocus)
        # have this widget (self) watch events for these
        self.spinBox.installEventFilter(self)

        self.slider.valueChanged.connect(self.spinBox.setValue)
        self.slider.valueChanged.connect(partial(self.sliderValueChangedCallback))
        self.slider.sliderPressed.connect(self.sliderPressedCallback)

        self.spinBox.valueChanged.connect(self.slider.setValue)

        self.horizontalLayout.addWidget(self.icon)
        self.horizontalLayout.addWidget(self.label)
        self.horizontalLayout.addWidget(self.slider)
        self.horizontalLayout.addWidget(self.spinBox)

        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout.setSpacing(2)

        self.setLayout(self.horizontalLayout)

        self.prxName = ''
        self.drvPlug = None
        self.linked = False
        self.currentlyEdited = False

# ===============================================================================
#     def mousePressEvent(self, event):
#         if event.type() == QEvent.MouseButtonPress:
#             print 'Mouse clicked'
#
#         super(ProxyItem, self).mousePressEvent(event)
# ===============================================================================

    def eventFilter(self, obj, event):
        # you could be doing different groups of actions
        # for different types of widgets and either filtering
        # the event or not.
        # Here we just check if its one of the layout widgets
        if self.horizontalLayout.indexOf(obj) != -1:
            # print 'Event type:', event.type()
            if event.type() == event.FocusIn and obj is self.spinBox:
                # print 'on widget:', obj
                self.clearListWidgetSelection(self.listWidgetProxyItems())
                self.itemFromProxyItem().setSelected(True)
            elif event.type() == event.Wheel:
                # print 'on widget:', obj,
                if not obj.hasFocus():
                    # print 'No focus!'
                    QCoreApplication.sendEvent(self.listWidgetProxyItems(), event)
                    return True
                else:
                    # print 'With focus!'
                    return False
                # print "Widget click", obj
                # if I returned True right here, the event
                # would be filtered and not reach the obj,
                # meaning that I decided to handle it myself

        # regardless, just do the default
        return super(QWidget, self).eventFilter(obj, event)

    def setText(self, text):
        """
        set the text of the custom QListWidget
        :param text: The unicode text
        """
        if isinstance(text, unicode):
            self.prxName = text
            shortName = nameLib.NameParser(text).getShortName()
            self.label.setText(shortName)

    def text(self):
        """
        Get the text of the custom QlistWidget
        :return Maya shortName of the proxy
        """
        return self.label.text()

    def proxyName(self):
        """
        Return the name of the proxy
        :return Maya long name of the proxy
        """
        return self.prxName

    def setIcon(self, name=None):
        """
        Assign an icon to the slider
        :param imagePath: The path of the icon
        """
        imagePath = path.join(path.dirname(__file__), "icons")
        iconFile = path.join(imagePath, name + ".png")
        if path.isfile(iconFile):
            pixmap = QPixmap(iconFile)
            pixmap.scaled(16, 16)
            self.icon.setScaledContents(True)
            self.icon.setPixmap(pixmap)
        else:
            self.icon.setPixmap(QPixmap())

    def setDrivenPlug(self, plug=None):
        """
        Register the plug driven by the pair slider/spinBox
        :param plug: Maya plug
        """
        self.drvPlug = plug
        if attributeLib.checkPlug(self.drvPlug) and ('long' == cmds.getAttr(self.drvPlug, type=True) or 'double' == cmds.getAttr(self.drvPlug, type=True)):
            value = cmds.getAttr(self.drvPlug)
            self.slider.blockSignals(True)
            self.spinBox.blockSignals(True)
            self.slider.setValue(value)
            self.spinBox.setValue(value)
            self.spinBox.blockSignals(False)
            self.slider.blockSignals(False)

    def drivenPlug(self):
        """
        Get the registerd driven plug
        :return Maya plug
        """
        return self.self.drvPlug

    def listWidgetProxyItems(self):
        """
        Return the parent QlistWidget
        :return QListWidget
        """
        return self.parentWidget().parentWidget()  # Two step above the customItem to find the QlistWidget

    def selectedProxyItems(self):
        """
        Return the selected proxyItems in the parent QListWidget
        :return list of ProxyItems
        """
        selected = []
        listWidget = self.listWidgetProxyItems()
        items = listWidget.selectedItems()
        for item in items:
            proxyItem = listWidget.itemWidget(item)
            if isinstance(proxyItem, ProxyItem):
                selected.append(proxyItem)

        return selected

    def isSelectedProxyItem(self):
        """
        Check if the current instance of proxyItem is selected in the QListWidget
        :return boolean
        """
        isSelected = False
        for proxyItem in self.selectedProxyItems():
            if proxyItem is self:
                isSelected = True
                break

        return isSelected

    def itemFromProxyItem(self):
        """
        Get the item from this custom item
        :return QListWidgetItem
        """
        item = None
        listWidget = self.listWidgetProxyItems()
        for i in xrange(listWidget.count()):
            item = listWidget.item(i)
            proxyItem = listWidget.itemWidget(item)
            if proxyItem is self:
                break

        return item

    @undoable
    def sliderPressedCallback(self):
        """
        Called when the user press on the slider
        """
        if not self.isSelectedProxyItem():
            listWidget = self.listWidgetProxyItems()
            self.clearListWidgetSelection(listWidget)
            item = self.itemFromProxyItem()
            item.setSelected(True)

    @undoable
    def sliderValueChangedCallback(self, value):
        """
        Called each time the slider is changed
        """
        if attributeLib.checkPlug(self.drvPlug):
            cmds.setAttr(self.drvPlug, value)

        # Now a test to verify if other sliders have been selected in the listWidget
        #
        listWidget = self.listWidgetProxyItems()
        if isinstance(listWidget, QListWidget):
            if self.isSelectedProxyItem():
                proxyItems = self.selectedProxyItems()
                for proxyItem in proxyItems:
                    if proxyItem is not self:
                        proxyItem.slider.setValue(value)

    def setSliderHidden(self, state):
        """
        Hide or unhide the group slider/spinBox
        :param state: hidden state
        """
        self.slider.setHidden(state)
        self.spinBox.setHidden(state)


class ProxiesToolBoxUI(QWidget, Ui_ProxiesTools, QtUtils):
    """
    Tool to handle the creation of proxies for a skinned object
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

        # Update the UI
        #
        self.hideProgressBar()

        self.iconsPath = path.join(path.dirname(__file__), "icons")
        self.ressource = Ressources(self.iconsPath)

        self.setWindowIcon(self.ressource.icon('proxiesToolBox'))

        self.pushButtonCreateProxies.setIcon(self.ressource.icon('proxyNew'))

        self.pushButtonPin.setIcon(self.ressource.icon('unpined'))
        self.pushButtonDefault.setIcon(self.ressource.icon('defaultProxiesList'))
        self.pushButtonExpand.setIcon(self.ressource.icon('expandProxiesList'))
        self.pushButtonRetract.setIcon(self.ressource.icon('retractProxiesList'))

        self.pushButtonEditProxy.setIcon(self.ressource.icon('proxyEdit'))
        self.pushButtonSelectFacetProxy.setIcon(self.ressource.icon('proxySelectFacet'))
        self.pushButtonCancelEditProxy.setIcon(self.ressource.icon('proxyEditCancel'))
        self.pushButtonUpdateProxy.setIcon(self.ressource.icon('proxyUpdate'))

        self.pushButtonFinalizeProxy.setIcon(self.ressource.icon('proxiesFinalize'))
        self.pushButtonDeleteProxy.setIcon(self.ressource.icon('proxyDelete'))
        self.pushButtonMergeProxy.setIcon(self.ressource.icon('proxyMerge'))
        self.pushButtonLinkProxies.setIcon(self.ressource.icon('proxyLink'))
        self.pushButtonFinalizeProxy.setIcon(self.ressource.icon('proxiesFinalize'))
        self.pushButtonRefreshProxies.setIcon(self.ressource.icon('proxiesRefresh'))

        self.pushButtonToggleManipsProxies.setIcon(self.ressource.icon('proxiesToggleManips'))
        self.pushButtonToggleCutProxies.setIcon(self.ressource.icon('proxiesToggleCut'))
        self.pushButtonIsolateProxies.setIcon(self.ressource.icon('proxiesIsolate'))

        # Restore the optionVars
        #
        self.isOptionVarExistsForWidget(self.checkBoxUseWeightThreshold)
        self.isOptionVarExistsForWidget(self.doubleSpinBoxWeightThreshold)
        self.isOptionVarExistsForWidget(self.checkBoxInternal)
        self.isOptionVarExistsForWidget(self.spinBoxMinFaceCount)

        self.isOptionVarExistsForWidget(self.groupBoxHistory)
        self.isOptionVarExistsForWidget(self.checkBoxAdjustOnBoundingBox)
        self.isOptionVarExistsForWidget(self.checkBoxAdvancedMode)
        self.isOptionVarExistsForWidget(self.checkBoxOnJointOrient)
        self.isOptionVarExistsForWidget(self.checkBoxAutoMirror)
        self.isOptionVarExistsForWidget(self.checkBoxReducePoly)
        self.isOptionVarExistsForWidget(self.spinBoxReductionAmount)

        # Install the UI callback
        #

        self.toolButtonProxiesCreation.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonProxiesCreation, self.frameProxiesCreation))
        self.collapseState(self.toolButtonProxiesCreation, self.frameProxiesCreation)

        self.pushButtonSkinCluster.clicked.connect(self.selectSkinClusterCallback)
        self.lineEditSkinCluster.editingFinished.connect(self.selectSkinClusterCallback)

        self.checkBoxUseWeightThreshold.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxUseWeightThreshold))
        self.doubleSpinBoxWeightThreshold.valueChanged.connect(partial(self.doubleSpinValueChangeCallback, self.doubleSpinBoxWeightThreshold))
        self.checkBoxInternal.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxInternal))
        self.spinBoxMinFaceCount.valueChanged.connect(partial(self.spinValueChangeCallback, self.spinBoxMinFaceCount))

        self.groupBoxHistory.clicked.connect(partial(self.groupBoxClickedCallback, self.groupBoxHistory))
        self.checkBoxAdjustOnBoundingBox.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxAdjustOnBoundingBox))
        self.checkBoxAdvancedMode.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxAdvancedMode))
        self.checkBoxOnJointOrient.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxOnJointOrient))
        self.checkBoxAutoMirror.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxAutoMirror))
        self.checkBoxReducePoly.stateChanged.connect(partial(self.checkBoxStateChangedCallback, self.checkBoxReducePoly))
        self.spinBoxReductionAmount.valueChanged.connect(partial(self.spinValueChangeCallback, self.spinBoxReductionAmount))

        self.pushButtonCreateProxies.clicked.connect(self.createProxiesCallback)

        self.toolButtonProxiesEdition.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonProxiesEdition, self.frameProxiesEdition))
        self.collapseState(self.toolButtonProxiesEdition, self.frameProxiesEdition)

        self.pushButtonProxiesGroup.clicked.connect(self.selectProxiesGroupCallback)
        self.lineEditProxiesGroup.editingFinished.connect(self.selectProxiesGroupCallback)

        self.pushButtonPin.toggled.connect(self.pinProxyItemsCallback)
        self.pushButtonDefault.clicked.connect(self.defaultListWidgetProxiesHeightCallback)
        self.pushButtonExpand.clicked.connect(self.expandListWidgetProxiesHeightCallback)
        self.pushButtonRetract.clicked.connect(self.retractListWidgetProxiesHeightCallback)

        self.pushButtonEditProxy.toggled.connect(self.enterEditCallback)
        self.pushButtonSelectFacetProxy.clicked.connect(self.selectPolyDelFacetCallback)
        self.pushButtonUpdateProxy.clicked.connect(self.updatePolyDelFacetCallback)

        self.pushButtonRefreshProxies.clicked.connect(self.refreshProxiesListCallBack)
        self.pushButtonDeleteProxy.clicked.connect(self.deleteProxiesCallback)
        self.pushButtonMergeProxy.clicked.connect(self.mergeProxiesCallback)
        self.pushButtonLinkProxies.clicked.connect(self.linkProxiesCallback)
        self.pushButtonFinalizeProxy.clicked.connect(self.finalizeProxiesCallback)

        self.pushButtonToggleManipsProxies.clicked.connect(self.toggleManipulators)
        self.pushButtonToggleCutProxies.clicked.connect(self.toggleCutPlane)
        self.pushButtonIsolateProxies.toggled.connect(self.isolateProxiesCallback)

        self.lineEditFilterProxies.textChanged.connect(self.filterProxiesCallback)
        self.listWidgetProxies.itemSelectionChanged.connect(self.proxyItemSelectionChanged)

        self.toolButtonProxiesLinkMirror.clicked.connect(partial(self.toggleCollapseCallback, self.toolButtonProxiesLinkMirror, self.frameProxiesLinkMirror))
        self.collapseState(self.toolButtonProxiesLinkMirror, self.frameProxiesLinkMirror)

        self.pushButtonAddGroup.clicked.connect(self.addProxiesGroupsCallback)
        self.pushButtonRemoveGroup.clicked.connect(self.removeProxiesGroupsCallback)
        self.pushButtonLinkMirrors.clicked.connect(self.linkMirrorProxiesCallback)

        # fill the class variable
        #
        self.skinCluster = ''
        self.useWeightThreshold = self.checkBoxUseWeightThreshold.checkState()
        self.weightThreshold = self.doubleSpinBoxWeightThreshold.value()
        self.internal = True if self.checkBoxInternal.checkState() else False
        self.minFaceCount = self.spinBoxMinFaceCount.value()

        self.keepHistory = self.groupBoxHistory.isChecked()
        self.adjustOnBoundingBox = self.checkBoxAdjustOnBoundingBox.checkState()
        self.advancedMode = self.checkBoxAdvancedMode.checkState()
        self.onJointOrient = self.checkBoxOnJointOrient.checkState()
        self.autoMirror = self.checkBoxAutoMirror.checkState()
        self.reducePoly = self.checkBoxReducePoly.checkState()
        self.reductionAmount = self.spinBoxReductionAmount.value()

        self.proxiesGroup = ''

        self.switchPlug = ''
        if cmds.optionVar(exists='proxiesSwitchPlug'):
            self.switchPlug = cmds.optionVar(query='proxiesSwitchPlug')

        self.proxyEdited = None

        self.modelPanel = 'modelPanel4'

        self.proxyItemsPined = []

        self.selectionChangedCallbackId = cmds.scriptJob(event=['SelectionChanged', self.syncSelectionCallback])
        print('[ProxiesToolBoxUI] ScriptJob id {0} created'.format(self.selectionChangedCallbackId))

    def closeEvent(self, *args):
        '''
        Capture the close event of the toolBox
        '''
        cmds.selectMode(o=True)
        cmds.selectType(allObjects=True)
        cmds.setToolTo('selectSuperContext')
        self.__del__()

    def __del__(self):
        '''
        Destructor
        '''
        self.removeSyncSelectionCallback()

        print 'Closing proxies ToolBox...'

    def removeSyncSelectionCallback(self):
        """
        Remove the callback on selectionChanged
        """
        if self.selectionChangedCallbackId:
            if cmds.scriptJob(exists=self.selectionChangedCallbackId):
                print 'Cleaning Selection scriptJob id: {0}'.format(self.selectionChangedCallbackId)
                cmds.scriptJob(kill=self.selectionChangedCallbackId)
                if cmds.scriptJob(exists=self.selectionChangedCallbackId):
                    cmds.warning('[ProxiesToolBoxUI.__del__] Unable to kill scriptjob id {0}'.format(self.selectionChangedCallbackId))

    def syncSelectionCallback(self):
        """
        Synchronize the selection in the viewPort with the selection in the UI
        """
        selection = cmds.ls(sl=True, l=True) or []
        if isinstance(self.listWidgetProxies, QListWidget):
            self.listWidgetProxies.blockSignals(True)
            if selection:
                for i, node in enumerate(selection):
                    if typeLib.ObjectType(node).isOfType('proxyTransform'):
                        if i == 0:  # first proxy found, we can clear the selection, this is to avoid to clear a the selection in the listwidget if a non prox node is selected
                            self.clearListWidgetSelection(self.listWidgetProxies)
                        results = self.findProxyItems(node)
                        if results:
                            results[0].setSelected(True)
                            self.listWidgetProxies.scrollToItem(results[0])
            else:
                self.clearListWidgetSelection(self.listWidgetProxies)

            self.listWidgetProxies.blockSignals(False)
        else:  # Kill himself
            self.removeSyncSelectionCallback()

    def findProxyItems(self, pattern, setHidden=False, hideOthers=True):
        """
        Search for proxies items
        """
        results = []
        count = self.listWidgetProxies.count()
        for i in xrange(count):
            item = self.listWidgetProxies.item(i)
            itemWidget = self.listWidgetProxies.itemWidget(item)
            prxName = ''
            if isinstance(itemWidget, ProxyItem):
                prxName = itemWidget.proxyName()

            if fnmatch.fnmatch(prxName, pattern):
                results.append(item)
                if setHidden:
                    if not hideOthers:
                        item.setHidden(True)
                    else:
                        item.setHidden(False)
            else:
                if setHidden:
                    if not hideOthers:
                        item.setHidden(False)
                    else:
                        item.setHidden(True)

        return results

    def hideProgressBar(self):
        """
        Hide the progressBar
        """
        self.proxiesProgressBar.setVisible(False)
        self.refreshUiHeight()

    def refreshUiHeight(self):
        """
        Refresh the height of the Ui each time a widget are hidden
        """
        return
        width = self.width()
        height = self.minimumSizeHint().height()
        QCoreApplication.processEvents()
        self.resize(width, height)

    def selectSkinClusterCallback(self):
        """
        Callback to store the skinCluster
        """
        self.skinCluster = ''

        deformerSelection = []
        if self.sender() is self.lineEditSkinCluster:
            if cmds.objExists(self.lineEditSkinCluster.text()):
                deformerSelection = cmds.ls(self.lineEditSkinCluster.text(), type='skinCluster') or []
        elif self.sender() is self.pushButtonSkinCluster:
            deformerSelection = cmds.ls(sl=True, type='skinCluster') or []

        if deformerSelection:
            deformer = deformerSelection[-1]
            self.skinCluster = deformer

        self.lineEditSkinCluster.setText(self.skinCluster)

        if not cmds.objExists(self.skinCluster):
            MGlobal.displayError('[selectSkinCluster] Invalid skinCluster supplied')

    def selectProxiesGroupCallback(self):
        """
        Callback to select a proxies group
        """
        self.proxiesGroup = ''

        selection = []
        if self.sender() is self.lineEditProxiesGroup:
            if cmds.objExists(self.lineEditProxiesGroup.text()):
                selection.append(self.lineEditProxiesGroup.text())
        elif self.sender() is self.pushButtonProxiesGroup:
            selection = cmds.ls(sl=True, type='transform') or []

        if selection and typeLib.ObjectType(selection[-1]).isOfType('proxiesGroup'):
            self.proxiesGroup = selection[-1]

        self.lineEditProxiesGroup.setText(self.proxiesGroup)

        if not cmds.objExists(self.proxiesGroup):
            MGlobal.displayError('[selectProxiesGroupCallback] Invalid proxies group supplied')
        else:
            self.refreshProxiesList()

    @undoable
    def createProxiesCallback(self):
        """
        Callback called by self.pushButtonCreateProxies
        """
        result = cmds.confirmDialog(title='Warning', message='''You're going to create proxies from skinCluster {0},\nbe sure the rig is in the bindPose'''.format(self.skinCluster), button=['Ok', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel', icon='warning')
        if result == 'Cancel':
            return

        createProxies = proxyTool.createProxies(self.skinCluster, None, self.useWeightThreshold, self.weightThreshold, self.internal, self.minFaceCount, self.adjustOnBoundingBox,
                                                self.keepHistory, self.advancedMode, self.onJointOrient, self.autoMirror, self.reducePoly, self.reductionAmount, verbose=False, progressBar=self.proxiesProgressBar)

        if createProxies:
            self.proxiesGroup = cmds.listRelatives(cmds.listRelatives(createProxies[0], p=True, fullPath=True, type='transform')[0], p=True, fullPath=True, type='transform')[0]
            self.lineEditProxiesGroup.setText(self.proxiesGroup)
            self.refreshProxiesList()

        self.refreshUiHeight()

    def refreshProxiesListCallBack(self):
        """
        Refresh the proxies list
        """
        self.refreshProxiesList(verbose=False)

    def clearProxiesList(self):
        """
        Clear the proxies list
        """
        self.listWidgetProxies.clear()

    def refreshProxiesList(self, verbose=False):
        """
        Refresh the listWidget with all the proxies of the group self.proxiesGroup
        """
        proxies = []
        if not self.proxiesGroup or not cmds.objExists(self.proxiesGroup):
            self.clearProxiesList()
            MGlobal.displayError('[refreshProxiesList] Invalid proxies group')
            return proxies

        dags = cmds.listRelatives(self.proxiesGroup, c=True, fullPath=True, type='transform') or []
        if dags:
            self.clearProxiesList()
            self.proxiesProgressBar.setMinimum(0)
            self.proxiesProgressBar.setMaximum(len(dags))
            self.proxiesProgressBar.setVisible(True)
            for dag in dags:
                children = cmds.listRelatives(dag, c=True, fullPath=True, type='transform') or []
                for child in children:
                    if typeLib.ObjectType(child).isOfType('proxyTransform'):
                        proxy = child
                        if self.proxyItemsPined and proxy not in self.proxyItemsPined:
                            continue

                        if verbose:
                            print 'Creating proxy item for:', proxy,
                        item = ProxyItem()
                        item.setText(proxy)
                        if cmds.attributeQuery('decimation', node=proxy, exists=True):
                            drivenPlug = '{0}.decimation'.format(proxy)
                            item.setDrivenPlug(drivenPlug)
                        else:
                            item.setSliderHidden(True)

                        if not proxyTool.isProxyLinkedToInfluence(proxy):
                            item.setIcon('proxiesToolBox')
                            item.linked = False
                        else:
                            item.setIcon('proxyLink')
                            item.linked = True

                        if verbose:
                            print 'link status:', item.linked,

                        myQListWidgetItem = QListWidgetItem(self.listWidgetProxies)
                        # Set size hint
                        myQListWidgetItem.setSizeHint(item.sizeHint())
                        # Add QListWidgetItem into QListWidget
                        self.listWidgetProxies.addItem(myQListWidgetItem)
                        self.listWidgetProxies.setItemWidget(myQListWidgetItem, item)

                        if proxyTool.isProxiesGroupInEditMode(self.proxiesGroup) and not proxyTool.isProxyCurrentlyEdited(proxy):
                            item.setHidden(True)
                            item.currentlyEdited = False
                        elif proxyTool.isProxiesGroupInEditMode(self.proxiesGroup) and proxyTool.isProxyCurrentlyEdited(proxy):
                            item.setHidden(False)
                            item.currentlyEdited = True

                        if self.proxyItemsPined and proxy in self.proxyItemsPined:
                            myQListWidgetItem.setHidden(False)
                            myQListWidgetItem.setSelected(True)

                        if verbose:
                            print 'edit status:', item.currentlyEdited

                        break  # proxy transform found

            if not proxyTool.isProxiesGroupInEditMode(self.proxiesGroup):  # No filter on only on item...
                self.filterProxies()

            self.proxiesProgressBar.reset()
            self.proxiesProgressBar.setVisible(False)

            self.refreshUiHeight()

    def itemsToProxies(self, items):
        """
        Convert the items selection in the listWidget to a Maya proxy selection
        :param list QListWidgetItem items: items
        :return Maya object list
        """
        proxies = []
        if items:
            for item in items:
                listWidget = item.listWidget()
                if isinstance(item, QListWidgetItem):
                    itemWidget = listWidget.itemWidget(item)
                    if isinstance(itemWidget, ProxyItem):
                        proxy = itemWidget.proxyName()
                        proxies.append(proxy)

        return proxies

    @undoable
    def proxyItemSelectionChanged(self):
        """
        Called each time a proxy is selected
        """
        if self.proxiesGroup and cmds.objExists(self.proxiesGroup) and not proxyTool.isProxiesGroupInEditMode(self.proxiesGroup):
            items = self.listWidgetProxies.selectedItems()
            proxies = self.itemsToProxies(items)
            if proxies:
                cmds.select(proxies)

    @undoable
    def deleteProxiesCallback(self):
        """
        Delete the selected proxies
        """
        if not self.proxiesGroup or not cmds.objExists(self.proxiesGroup):
            self.clearProxiesList()
            MGlobal.displayError('[deleteProxiesCallback] Invalid proxies group')
            return

        items = self.listWidgetProxies.selectedItems()
        proxies = self.itemsToProxies(items)
        if proxies:
            for i, proxy in enumerate(proxies):
                try:
                    proxyGroup = cmds.listRelatives(proxy, p=True, fullPath=True, type='transform')[0]
                    if cmds.objExists(proxyGroup) and not cmds.lockNode(proxyGroup, q=True)[0] and not cmds.referenceQuery(proxyGroup, isNodeReferenced=True):
                        cmds.delete(proxyGroup)
                        proxyItem = items[i]
                        row = self.listWidgetProxies.row(proxyItem)
                        self.listWidgetProxies.takeItem(row)
                except:
                    MGlobal.displayError('[deleteProxiesCallback] Unable to delete proxy {0}'.format(proxy))

            self.refreshProxiesList()

    @undoable
    def finalizeProxiesCallback(self):
        """
        Store the different proxies in the rig
        """
        if not self.proxiesGroup or not cmds.objExists(self.proxiesGroup):
            self.clearProxiesList()
            MGlobal.displayError('[finalizeProxiesCallback] Invalid proxies group')
            return

        result = cmds.promptDialog(title='Switch plug name', message='Enter Name:', button=['OK', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel', text=self.switchPlug)
        if result == 'OK':
            self.switchPlug = cmds.promptDialog(query=True, text=True)
            if not self.switchPlug:
                cmds.confirmDialog(title='Error', message='Invalid switch plug', button=['Ok'], defaultButton='Ok', dismissString='Ok', icon='critical')
                return
            else:
                node = attributeLib.nodeFromPlug(self.switchPlug)
                if cmds.objExists(node) and node != self.proxiesGroup:
                    cmds.optionVar(sv=['proxiesSwitchPlug', self.switchPlug])
                    items = self.listWidgetProxies.selectedItems()
                    proxies = self.itemsToProxies(items)
                    if not proxies:
                        proxyTool.finalizeProxies(self.proxiesGroup, switchPlug=self.switchPlug, progressBar=self.proxiesProgressBar)
                    else:
                        for proxy in proxies:
                            proxyTool.finalizeProxy(cmds.listRelatives(proxy, p=True, fullPath=True, type='transform')[0], switchPlug=self.switchPlug)

                    self.refreshProxiesList()

                else:
                    cmds.confirmDialog(title='Error', message='Invalid node {0}'.format(node), button=['Ok'], defaultButton='Ok', dismissString='Ok', icon='critical')

    @undoable
    def toggleManipulators(self):
        """
        Toggle the visibility of the proxies manipulators and the cutting plane
        """
        if not self.proxiesGroup or not cmds.objExists(self.proxiesGroup):
            self.clearProxiesList()
            MGlobal.displayError('[toggleManipulators] Invalid proxies group')
            return

        items = self.listWidgetProxies.selectedItems()
        proxies = self.itemsToProxies(items)
        if proxies:
            for _, proxy in enumerate(proxies):
                if cmds.attributeQuery('showManipulators', node=proxy, exists=True):
                    cmds.setAttr('{0}.showManipulators'.format(proxy), not cmds.getAttr('{0}.showManipulators'.format(proxy)))
                    for nodeType in ['baseLoc', 'tipLoc']:
                        loc = proxyTool.getProxyNode(proxy, nodeType=nodeType)
                        if cmds.objExists(loc) and cmds.attributeQuery('showCutPlane', node=loc, exists=True):
                            cmds.setAttr('{0}.showCutPlane'.format(loc), cmds.getAttr('{0}.showManipulators'.format(proxy)))

    @undoable
    def toggleCutPlane(self):
        """
        Toggle the cutting of the proxies
        """
        if not self.proxiesGroup or not cmds.objExists(self.proxiesGroup):
            self.clearProxiesList()
            MGlobal.displayError('[toggleCutPlane] Invalid proxies group')
            return

        items = self.listWidgetProxies.selectedItems()
        proxies = self.itemsToProxies(items)
        if proxies:
            for _, proxy in enumerate(proxies):
                if cmds.attributeQuery('disableBaseCut', node=proxy, exists=True):
                    cmds.setAttr('{0}.disableBaseCut'.format(proxy), not cmds.getAttr('{0}.disableBaseCut'.format(proxy)))

                if cmds.attributeQuery('disableTipCut', node=proxy, exists=True):
                    cmds.setAttr('{0}.disableTipCut'.format(proxy), not cmds.getAttr('{0}.disableTipCut'.format(proxy)))

    @undoable
    def enterEditCallback(self, checkedState):
        """
        Enter proxy edit mode
        """
        if not self.proxiesGroup or not cmds.objExists(self.proxiesGroup):
            self.clearProxiesList()
            MGlobal.displayError('[enterEditCallback] Invalid proxies group')
            return

        if checkedState:  # entering edit mode
            if not proxyTool.isProxiesGroupInEditMode(self.proxiesGroup):
                items = self.listWidgetProxies.selectedItems()
                proxies = self.itemsToProxies(items)
                if len(proxies) != 1:
                    cmds.confirmDialog(title='Enter edit mode', message='Only one proxy can be edited at the same time', button=['Ok'], defaultButton='Ok', dismissString='Ok', icon='critical')
                    return
                proxy = proxies[0]
                if not proxyTool.isProxyCurrentlyEdited(proxy):
                    cmds.connectAttr('{0}.message'.format(proxy), '{0}.edited'.format(self.proxiesGroup), force=True)

                    self.proxyEdited = proxy

                    proxyTool.editProxy(proxy, modelPanel=self.modelPanel, verbose=False)

                else:  # Should normally nerver go here
                    cmds.confirmDialog(title='Enter edit mode', message='The proxy {0} is currently in edit mode'.format(proxy), button=['Ok'], defaultButton='Ok', dismissString='Ok', icon='critical')
            else:
                proxy = proxyTool.getCurrentlyEditedProxy(self.proxiesGroup)
                result = cmds.confirmDialog(title='Enter edit mode', message='Proxy {0} is currently edited'.format(proxy), button=['Ok', 'Cancel'], defaultButton='Ok', cancelButton='Cancel', dismissString='Cancel', icon='warning')
                if result == 'Cancel':
                    cmds.disconnectAttr('{0}.message'.format(proxy), '{0}.edited'.format(self.proxiesGroup))
                    # leave the edit mode by uncheck the edit button
                    #
                    self.pushButtonCancelEditProxy.click()
                else:
                    proxyTool.editProxy(proxy, modelPanel=self.modelPanel, verbose=False)

        else:
            if proxyTool.isProxiesGroupInEditMode(self.proxiesGroup):
                proxy = proxyTool.getCurrentlyEditedProxy(self.proxiesGroup)

                result = cmds.confirmDialog(title='Leaving edit mode', message='Would you want to apply modifications on Proxy {0}'.format(proxy), button=['Ok', 'Cancel'], defaultButton='Ok', cancelButton='Cancel', dismissString='Cancel', icon='question')
                update = True
                if result == 'Cancel':
                    update = False

                proxyTool.updateProxy(proxy, update=update, modelPanel=self.modelPanel, verbose=False)

                cmds.disconnectAttr('{0}.message'.format(proxy), '{0}.edited'.format(self.proxiesGroup))
                mirrorProxy = proxyTool.getProxyNode(proxy, nodeType='mirrorProxy')
                if mirrorProxy and cmds.objExists(mirrorProxy):
                    result = cmds.confirmDialog(title='Leaving edit mode', message='''A mirror is registered for proxy {0}, should the mirror's facets be updated?'''.format(proxy), button=['Ok', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel', icon='question')
                    if result == 'Ok':
                        proxyTool.mirrorProxyFacets(proxy, direction='-x', update=True, progressBar=self.proxiesProgressBar)

        self.refreshProxiesList()

        if self.proxyEdited:
            self.clearListWidgetSelection(self.listWidgetProxies)
            if checkedState:
                results = self.findProxyItems(self.proxyEdited, setHidden=True)
            else:
                results = self.findProxyItems(self.proxyEdited)
            if results:
                self.listWidgetProxies.scrollToItem(results[0])
                results[0].setSelected(True)

            if not checkedState:
                self.proxyEdited = None

    @undoable
    def selectPolyDelFacetCallback(self):
        """
        Restore the polyDelFacet facet selection
        """
        if not self.proxiesGroup or not cmds.objExists(self.proxiesGroup):
            self.clearProxiesList()
            MGlobal.displayError('[selectPolyDelFacetCallback] Invalid proxies group')
            return

        if proxyTool.isProxiesGroupInEditMode(self.proxiesGroup):
            proxy = proxyTool.getCurrentlyEditedProxy(self.proxiesGroup)

            result = cmds.confirmDialog(title='Warning', message='The current facet selection will be lost', button=['Ok', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel', icon='warning')
            if result == 'Cancel':
                return

            polyDelFacet = proxyTool.getProxyNode(proxy, nodeType='polyDelFacet')
            if cmds.objExists(polyDelFacet):
                inputShapes = cmds.listConnections('{0}.inputPolymesh'.format(polyDelFacet), s=True, d=False, type='mesh', shapes=True) or []
                if not inputShapes:
                    cmds.error('[selectPolyDelFacetCallback] Unable to find input mesh for proxy {0}'.format(proxy))

                inputShape = inputShapes[0]
                inputTransform = dagLib.getFirstTransform(inputShape)

                faces = cmds.getAttr('{0}.inputComponents'.format(polyDelFacet)) or []
                if not faces:
                    cmds.error('[selectPolyDelFacetCallback] Unable to retreive the face from the proxy {0}'.format(proxy))

                allFaces = [face.split('.')[-1] for face in cmds.ls('{0}.f[*]'.format(inputShape), fl=True)]
                facesToSelect = list(set(allFaces) - set(faces))

                # set the selection mode and type
                #
                if cmds.selectMode(query=True, object=True):
                    cmds.selectType(objectComponent=True, allComponents=False)
                    cmds.selectType(objectComponent=True, facet=True)
                else:
                    cmds.selectType(allComponents=False)
                    cmds.selectType(facet=True)

                cmds.selectMode(component=True)
                cmds.hilite(inputShape)
                selection = []
                for face in facesToSelect:
                    selection.append('{0}.{1}'.format(inputTransform, face))

                cmds.select(selection)

    @undoable
    def updatePolyDelFacetCallback(self):
        """
        Update the polyDelFacet during an edition
        """
        if not self.proxiesGroup or not cmds.objExists(self.proxiesGroup):
            self.clearProxiesList()
            MGlobal.displayError('[selectPolyDelFacetCallback] Invalid proxies group')
            return

        if proxyTool.isProxiesGroupInEditMode(self.proxiesGroup):
            proxy = proxyTool.getCurrentlyEditedProxy(self.proxiesGroup)

            result = cmds.confirmDialog(title='Warning', message='The current proxy facets are going to be updated', button=['Ok', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel', icon='warning')
            if result == 'Cancel':
                return

            proxyTool.updateProxyPolyDelFacet(proxy)
            mirrorProxy = proxyTool.getProxyNode(proxy, nodeType='mirrorProxy')
            if mirrorProxy and cmds.objExists(mirrorProxy):
                result = cmds.confirmDialog(title='Info', message='''A mirror is registered for proxy {0}, should the mirror's facets be updated?'''.format(proxy), button=['Ok', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel', icon='question')
                if result == 'Ok':
                    proxyTool.mirrorProxyFacets(proxy, direction='-x', update=True, progressBar=self.proxiesProgressBar)

    @undoable
    def mergeProxiesCallback(self):
        """
        Merge the n first selected proxies to the last selected
        """
        if not self.proxiesGroup or not cmds.objExists(self.proxiesGroup):
            self.clearProxiesList()
            MGlobal.displayError('[mergeProxiesCallback] Invalid proxies group')
            return

        selectedItems = self.listWidgetProxies.selectedItems()
        if len(selectedItems) > 1:
            proxies = self.itemsToProxies(selectedItems)
            proxyTool.mergeProxies(proxies[-1], *proxies[:-1])
            self.refreshProxiesList()
        else:
            MGlobal.displayError('[mergeProxiesCallback] Select at least two proxies')

    @undoable
    def isolateProxiesCallback(self, checkedState):
        """
        Isolate the selected proxies
        """
        if not self.proxiesGroup or not cmds.objExists(self.proxiesGroup):
            self.clearProxiesList()
            MGlobal.displayError('[mergeProxiesCallback] Invalid proxies group')
            return
        if checkedState:  # entering isolate
            selectedItems = self.listWidgetProxies.selectedItems()
            if len(selectedItems):
                proxies = self.itemsToProxies(selectedItems)
                proxiesGroups = []
                for proxy in proxies:
                    proxiesGroups.append(cmds.listRelatives(proxy, p=True, fullPath=True, type='transform')[0])

                if cmds.isolateSelect(self.modelPanel, query=True, state=True):
                    cmds.isolateSelect(self.modelPanel, state=False)

                cmds.selectMode(o=True)
                cmds.select(cl=True)
                cmds.isolateSelect(self.modelPanel, state=True)
                cmds.select(proxiesGroups)
                cmds.isolateSelect(self.modelPanel, addSelected=True)
                cmds.select(proxies)

        else:
            cmds.isolateSelect(self.modelPanel, state=False)

    def filterProxies(self):
        """
        Filter the proxies to display
        """
        pattern = self.lineEditFilterProxies.text()
        self.filterProxiesCallback(pattern)

    def filterProxiesCallback(self, pattern):
        """Allows to filter by name the proxies item
        :param str pattern: the shell style pattern to find
        :return: The filtered item or None
        :rtype: list or None
        """
        toShow = []
        if not len(pattern):
            pattern = '*'

        for i in xrange(self.listWidgetProxies.count()):
            item = self.listWidgetProxies.item(i)
            itemWidget = self.listWidgetProxies.itemWidget(item)
            text = ''
            if itemWidget is None:
                text = item.text()
            elif isinstance(itemWidget, ProxyItem):
                text = itemWidget.text()

            if fnmatch.fnmatch(text, pattern):
                toShow.append(item)
                item.setHidden(False)
            else:
                item.setHidden(True)

    @undoable
    def linkProxiesCallback(self):
        """
        Link/unlink the selected proxies to their matching influences
        """
        if not self.proxiesGroup or not cmds.objExists(self.proxiesGroup):
            self.clearProxiesList()
            MGlobal.displayError('[mergeProxiesCallback] Invalid proxies group')
            return

        result = cmds.confirmDialog(title='Warning', message='''You're going to link proxies to the rig in order to test them,\nbe sure the rig is in the bindPose''', button=['Ok', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel', icon='Warning')
        if result == 'Cancel':
            return

        selectedItems = self.listWidgetProxies.selectedItems()
        if selectedItems:
            proxies = self.itemsToProxies(selectedItems)
            for proxy in proxies:
                if not proxyTool.isProxyLinkedToInfluence(proxy):
                    proxyTool.linkProxyToInfluence(proxy)
                else:
                    proxyTool.unlinkProxyToInfluence(proxy)

            self.refreshProxiesList()

    def addProxiesGroupsCallback(self):
        """
        Add proxiesGroups to the listWidget
        """
        selection = cmds.ls(sl=True, tr=True) or []
        for item in selection:
            if typeLib.ObjectType(item).isOfType('proxiesGroup') and not self.isItemInListWidget(self.listWidgetProxiesGroups, item):
                self.listWidgetProxiesGroups.addItem(item)

    def removeProxiesGroupsCallback(self):
        """
        Remove proxiesGroups
        """
        items = self.listWidgetProxiesGroups.selectedItems()
        if items:
            self.removeItemsFromListWidget(self.listWidgetProxiesGroups, items)

    @undoable
    def linkMirrorProxiesCallback(self):
        """
        Link the mirror proxies
        """
        proxiesGroups = []
        selectedItems = self.listWidgetProxiesGroups.selectedItems()
        for item in selectedItems:
            proxiesGroup = item.text()
            if cmds.objExists(proxiesGroup):
                proxiesGroups.append(proxiesGroup)

        if not proxiesGroups:
            cmds.confirmDialog(title='Warning', message='''No proxies groups selected''', button=['Ok'], defaultButton='Ok', dismissString='Ok', icon='Warning')
            return

        mirrors = proxyTool.linkMirrorProxies(proxiesGroups, onJointOrient=self.onJointOrient, verbose=True, progressBar=self.proxiesProgressBar)

        return mirrors

    def defaultListWidgetProxiesHeightCallback(self):
        """
        Reset the height of the listWidgetProxies
        """
        self.listWidgetProxies.setMinimumHeight(75)

    def expandListWidgetProxiesHeightCallback(self):
        """
        Increase the height of the listWidgetProxies
        """
        self.listWidgetProxies.setMinimumHeight(self.listWidgetProxies.size().height() + 25)

    def retractListWidgetProxiesHeightCallback(self):
        """
        Increase the height of the listWidgetProxies
        """
        self.listWidgetProxies.setMinimumHeight(max(self.listWidgetProxies.size().height() - 25, 75))

    def pinProxyItemsCallback(self, checkedState):
        """
        Pin the proxyItems in the listWidget
        """
        if checkedState:
            self.pushButtonPin.setIcon(self.ressource.icon('pinned'))
            count = self.listWidgetProxies.count()
            allItems = [self.listWidgetProxies.item(i) for i in xrange(count)]
            selectedItems = self.listWidgetProxies.selectedItems()
            for item in allItems:
                proxyItem = self.listWidgetProxies.itemWidget(item)
                for selectedItem in selectedItems:
                    if selectedItem is item:
                        self.proxyItemsPined.append(proxyItem.proxyName())
                        break
        else:
            del self.proxyItemsPined[:]
            self.pushButtonPin.setIcon(self.ressource.icon('unpined'))

        self.refreshProxiesList()












