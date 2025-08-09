'''
Created on 30 oct. 2015

@author: ogeorges
'''

from functools import partial
import imp, json

from maya import cmds
from maya.api.OpenMaya import MGlobal
from maya.OpenMayaUI import MQtUtil
from os import path
import sys

#from uas.maya.common import get_maya_main_window
from uas.common.ui.qt_abstraction import Qt
from uas.common.ui.qt_abstraction import QMainWindow, QWidget, QTreeWidgetItem, QMenu, QCursor, QTabWidget, QVBoxLayout, QScrollArea, QLineEdit
from foundations.guiLib import QtUtils, Ressources
from pluginsManager import Ui_pluginsManager
import shiboken2 as shiboken

__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2015 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class Plugin(object):
    def __init__(self):
        self.name = ''
        self.path = ''
        self.moduleName = ''
        self.extension = ''
        self.className = ''
        self.iconPath = ''
        self.iconName = ''
        self.loaded = False
        self.description = ''
        self.vendor = ''
        self.version = ''
        self.instance = None
        self.tabWidget = None
        self.tab = None

    def loadPlugin(self):
        """
        Load in the UI the plugin
        :return: success if the plug was loaded
        """
        success = True
        if not path.isdir(self.path):
            raise IOError('[loadPlugin] Path {0} does not exist'.format(self.path))

        pythonPath = sys.path
        if self.path not in pythonPath:
            sys.path.append(self.path)

        moduleFile = path.join(self.path, (self.moduleName + '.' + self.extension))
        if path.isfile(moduleFile):
            print 'Load module:', self.moduleName
            try:
                if self.extension == 'py':
                    imp.load_source(self.moduleName, moduleFile)
                elif self.extension == 'pyc':
                    imp.load_compiled(self.moduleName, moduleFile)
            except:
                raise
        else:
            raise IOError('[loadPlugin] File {0} does not exist'.format(moduleFile))

        return success

    def unloadPlugin(self):
        """
        Unload the the plugin
        :return: success if the plug was unloaded
        """
        success = True
        if self.instance and isinstance(self.tabWidget, QTabWidget) and self.tab is not None:
            index = self.tabWidget.indexOf(self.tab)
            self.tabWidget.removeTab(index)
            # test 19/05/2016 to call directly __del__
            # if hasattr(self.instance, '__del__'):
            self.instance.close()
            del self.instance
            self.instance = None
            self.tabWidget = None
            self.tab = None

        loadedModules = sorted(sys.modules)
        unloaded = False
        for module in loadedModules:
            if self.moduleName in module:
                del sys.modules[module]
                print 'Unload module:', module
                unloaded = True
        if not unloaded:
            print 'Nothing to unload'

        return success


class PluginsManagerUI(QWidget, Ui_pluginsManager, QtUtils):
    """Class to handle plugins system in the main tool
    """
    def __init__(self, parent=None):
        """
        :param parent: The widget parent
        """
        parent = parent or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)

        QWidget.__init__(self, parent)
        self.setupUi(self)
        if isinstance(parent, QMainWindow):
            self.setWindowFlags(Qt.Window)

        self.modulePath = path.normpath(path.dirname(__file__))
        self.iconPath = path.normpath(path.join(self.modulePath, "icons"))

        # UI updates
        #
        ressource = Ressources(self.iconPath)
        self.setWindowIcon(ressource.icon('pluginIcon'))
        # Add contextMenu treeWidgetRegisteredPlugins
        #
        self.treeWidgetRegisteredPlugins.setContextMenuPolicy(Qt.CustomContextMenu)
        self.treeWidgetRegisteredPlugins.customContextMenuRequested.connect(self.menuContextTreeWidgetRegisteredPlugins)
        # callbacks
        #
        self.pushButtonSelectPluginsSettings.clicked.connect(partial(self.choosePluginsSettingsCallback, self.lineEditPluginsSettings, '*.json', 'Choose plug-ins settings File', 'Choose'))
        self.pushButtonSelectPluginsSettings.clicked.connect(self.refreshPluginListCallback)

        self.lineEditPluginsSettings.returnPressed.connect(self.lineEditReturnPressedCallback)
        self.lineEditPluginsSettings.returnPressed.connect(self.refreshPluginListCallback)

        self.treeWidgetRegisteredPlugins.itemChanged.connect(partial(self.itemChangedCallback, verbose=False))
        # OptionVars update
        #
        self.isOptionVarExistsForWidget(self.lineEditPluginsSettings)
        # Class filling
        #
        filename = self.lineEditPluginsSettings.text()
        if filename:
            self.jsonPath = filename
        else:
            self.jsonPath = path.join(self.modulePath, "settings/plugins.json")

        self.version = ''
        self.production = ''

        self.registeredPlugins = []
        self.loadedPlugins = {}
        self.tabWidget = None
        # UI filling
        #
        self.refreshPluginListCallback()

    def menuContextTreeWidgetRegisteredPlugins(self, point):
        """
        Draw the context menu of the treeWidgetRegisteredPlugins
        :param point: Where the draw of the menu starts
        """
        treeWidgetItem = self.treeWidgetRegisteredPlugins.currentItem()
        treeWidgetItemsList = []
        selectionLength = 0
        treeWidget = None  # @UnusedVariable
        currentColumn = 0  # @UnusedVariable
        if isinstance(treeWidgetItem, QTreeWidgetItem):
            treeWidgetItemsList = self.treeWidgetRegisteredPlugins.selectedItems()
            selectionLength = len(treeWidgetItemsList)
            currentColumn = self.treeWidgetRegisteredPlugins.currentColumn()  # @UnusedVariable

        menu = QMenu(self)

        action = menu.addAction("Refresh plug-ins list")
        action.triggered.connect(self.refreshPluginListCallback)

        menu.addSeparator()

        menu.exec_(QCursor.pos())

    def lineEditReturnPressedCallback(self):
        """
        Called each time return is pressed in the lineEdit
        """
        lineEdit = self.sender()
        lineEditName = lineEdit.objectName()
        text = lineEdit.text()
        oVar = lineEditName + 'OptionVar'
        cmds.optionVar(stringValue=(oVar, text))
        self.jsonPath = text

    def choosePluginsSettingsCallback(self, lineEdit, fileFilter, caption, okCaption, fileMode=1):
        '''
        Generic callback to choose a file, fill a lineEdit with the filename and store it in an optionVar
        '''
        filename = ''
        folder = ''
        if isinstance(lineEdit, QLineEdit):
            lineEditName = lineEdit.objectName()
            oVar = lineEditName + 'OptionVar'
            if cmds.optionVar(exists=oVar):
                filename = cmds.optionVar(query=oVar)
                folder = path.dirname(filename)
            else:
                folder = cmds.internalVar(userWorkspaceDir=True)

            filenames = cmds.fileDialog2(caption=caption, startingDirectory=folder, fileFilter=fileFilter, fileMode=fileMode, dialogStyle=2, okCaption=okCaption)
            if filenames:
                self.jsonPath = filenames[0]
                lineEdit.setText(self.jsonPath)
                cmds.optionVar(stringValue=(oVar, self.jsonPath))

    def itemChangedCallback(self, *args, **kwargs):
        """
        """
        widgetItem = args[0]
        column = args[1]
        if column == 1:  # The user want to load or unload a plug-in
            treeWidget = widgetItem.treeWidget()
            #index = treeWidget.indexOfTopLevelItem(widgetItem)
            index = treeWidget.indexFromItem(widgetItem).row()
            if widgetItem.checkState(column) == Qt.Checked:
                message = 'Loaded'
                loadedState = True
            else:
                message = 'Unloaded'
                loadedState = False

            treeWidget.blockSignals(True)

            ovarName = (self.registeredPlugins[index].className) + 'OVar'
            cmds.optionVar(iv=(ovarName, loadedState))
            if loadedState:
                try:
                    if self.registeredPlugins[index].className not in self.loadedPlugins:
                        if self.registeredPlugins[index].loadPlugin():
                            if getattr(sys.modules[self.registeredPlugins[index].moduleName], self.registeredPlugins[index].className):  # sys.modules[moduleName] send a loaded object
                                cls = getattr(sys.modules[self.registeredPlugins[index].moduleName], self.registeredPlugins[index].className)  # return module.object class

                                if not self.tabWidget:
                                    self.tabWidget = QTabWidget(self.groupBoxPlugins)

                                    if kwargs.get('verbose', False):
                                        print self.tabWidget.objectName(), self.tabWidget.parentWidget().objectName()

                                    layout = self.groupBoxPlugins.layout()
                                    layout.addWidget(self.tabWidget)
                                    if kwargs.get('verbose', False):
                                        print layout.objectName(), layout.parentWidget().objectName()

                                if self.tabWidget:
                                    scrollArea = QScrollArea()
                                    instance = cls()  # instance the class and save the instance in a dictionnary
                                    scrollArea.setWidget(instance)
                                    scrollArea.setWidgetResizable(True)

                                    ressource = Ressources(self.registeredPlugins[index].iconPath)
                                    icon = ressource.icon(self.registeredPlugins[index].iconName)
                                    self.tabWidget.addTab(scrollArea, icon, self.registeredPlugins[index].name)

                                    self.registeredPlugins[index].instance = instance
                                    self.registeredPlugins[index].tabWidget = self.tabWidget
                                    self.registeredPlugins[index].tab = scrollArea

                                    self.registeredPlugins[index].loaded = loadedState
                                    self.loadedPlugins[self.registeredPlugins[index].className] = instance
                                    print 'Loading plug-in {0}.{1}'.format(self.registeredPlugins[index].moduleName, self.registeredPlugins[index].className)

                except IOError:
                    message = 'IOError'
                    widgetItem.setCheckState(1, Qt.Unchecked)
                    widgetItem.setDisabled(True)
                except ImportError:
                    message = 'ImportError'
                    widgetItem.setCheckState(1, Qt.Unchecked)
                    widgetItem.setDisabled(True)
            else:
                try:
                    if self.registeredPlugins[index].className in self.loadedPlugins:
                        if self.registeredPlugins[index].unloadPlugin():
                            self.registeredPlugins[index].loaded = loadedState
                            self.loadedPlugins.pop(self.registeredPlugins[index].className, None)
                            print 'Unloading plug-in {0}.{1}'.format(self.registeredPlugins[index].moduleName, self.registeredPlugins[index].className)
                            # Clean the tabWidget
                            #
                            tabCount = self.tabWidget.count()
                            if not tabCount:
                                self.tabWidget.deleteLater()
                                self.tabWidget = None

                except:
                    widgetItem.setCheckState(1, Qt.Checked)

            widgetItem.setText(column, message)
            treeWidget.blockSignals(False)

    def refreshPluginListCallback(self):
        """
        Refresh the list based on the json file
        """
        self.deregisterPlugins(verbose=False)
        self.registerPlugins(verbose=False)
        self.refreshPluginList()

    def refreshPluginList(self):
        """
        Refresh the treeWidget with all the plugins
        """
        self.treeWidgetRegisteredPlugins.clear()
        for i, plugin in enumerate(self.registeredPlugins):
            pluginItem = QTreeWidgetItem(self.treeWidgetRegisteredPlugins)
            if not plugin.path:
                plugin.path = self.modulePath
                self.registeredPlugins[i].path = self.modulePath

            pluginItem.setText(0, plugin.name)

            if not plugin.icon_path:
                plugin.icon_path = self.iconPath
                self.registeredPlugins[i].iconPath = self.iconPath
            if not plugin.iconName:
                plugin.iconName = 'pluginIcon'
                self.registeredPlugins[i].iconName = 'pluginIcon'
            ressource = Ressources(plugin.icon_path)
            icon = ressource.icon(plugin.iconName)
            pluginItem.setIcon(0, icon)

            ovarName = (plugin.className) + 'OVar'
            isPluginLoaded = plugin.loaded
            print plugin.name, 'loaded:', isPluginLoaded
            if cmds.optionVar(exists=ovarName):
                isPluginLoaded = cmds.optionVar(query=ovarName)
                self.registeredPlugins[i].loaded = isPluginLoaded
            else:
                cmds.optionVar(iv=(ovarName, isPluginLoaded))

            if isPluginLoaded:
                pluginItem.setCheckState(1, Qt.Checked)
            else:
                pluginItem.setCheckState(1, Qt.Unchecked)

            pluginItem.setText(2, plugin.description)

            infos = 'Path: {0}\nModule: {1}\nClass: {2}\nVendor: {3}\nVersion: {4}'.format(plugin.path, plugin.moduleName, plugin.className, plugin.vendor, plugin.version)
            pluginItem.setToolTip(0, infos)

        for i in range(self.treeWidgetRegisteredPlugins.columnCount()):
            self.treeWidgetRegisteredPlugins.resizeColumnToContents(i)
            width = self.treeWidgetRegisteredPlugins.columnWidth(i)
            self.treeWidgetRegisteredPlugins.setColumnWidth(i, (width + 10))

    def isPluginAlreadyRegistered(self, plugin):
        """
        Check if a plug-in has been already registered
        :param plugin: Plugin object
        :rtyp: boolean
        """
        isRegistered = False
        for registeredPlugin in self.registeredPlugins:
            if (plugin.moduleName == registeredPlugin.moduleName) and (plugin.className == registeredPlugin.className):
                isRegistered = True
                break

        return isRegistered

    def registerPlugins(self, verbose=False):
        """
        Register all the plug-ins found in the plugins.json file in the same folder than this module
        :param verbose: Debug variable
        """
        if path.isfile(self.jsonPath):
            with open(self.jsonPath, 'r') as pluginsFile:
                obj_dict = json.load(pluginsFile)
                if '__class__' in obj_dict:
                    if obj_dict['__class__'] == 'Plugins':
                        print('Registered plug-ins file found at "{0}"'.format(self.jsonPath))

                        if '__production__' in obj_dict:
                            self.production = obj_dict['__production__']

                        if '__version__' in obj_dict:
                            self.version = obj_dict['__version__']
                        print('Register plug-ins for production {0}, file version {1}'.format(self.production, self.version))

                        if 'plugins' in obj_dict:
                            plugins = obj_dict['plugins']
                            for p in plugins:
                                plugin = Plugin()
                                for key, value in p.items():
                                    if hasattr(plugin, key):
                                        setattr(plugin, key, value)
                                if not self.isPluginAlreadyRegistered(plugin):
                                    self.registeredPlugins.append(plugin)
                                else:
                                    MGlobal.displayWarning('[registerPlugins] Plug-in {0}.{1} already registered'.format(plugin.moduleName, plugin.className))
                    else:
                        MGlobal.displayWarning('[registerPlugins] File {0} is not a plug-ins settings file'.format(self.jsonPath))
        else:
            MGlobal.displayWarning('[registerPlugins] File {0} does not exist'.format(self.jsonPath))

    def deregisterPlugins(self, verbose=False):
        """
        Deregister all the registered plug-ins
        :param verbose: Debug variable
        """
        if not self.registeredPlugins:
            return

        for _, plugin in enumerate(self.registeredPlugins[:]):  # iterate on a copy
            if plugin.className in self.loadedPlugins:  # The plug-in is loaded
                if plugin.unloadPlugin():
                    self.loadedPlugins.pop(plugin.className, None)
                    tabCount = self.tabWidget.count()
                    if not tabCount:
                        self.tabWidget.deleteLater()
                        self.tabWidget = None
                else:
                    raise RuntimeError('[deregisterPlugins] Unable to unload plug-in {0}'.format(plugin.className))

            self.registeredPlugins.remove(plugin)
            print 'Deregistering plug-in:', plugin.className

        self.refreshPluginList()




