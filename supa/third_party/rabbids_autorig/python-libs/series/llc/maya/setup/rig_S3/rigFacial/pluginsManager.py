# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'D:/workspace/LLCProductionDev/Maya/Scripts/common/rigFacial/ui/pluginsManager.ui'
#
# Created: Thu Jan 07 10:45:06 2016
#      by: pyside-uic 0.2.14 running on PySide 1.1.1
#
# WARNING! All changes made in this file will be lost!

from uas.common.ui import qt_abstraction

class Ui_pluginsManager(object):
    def setupUi(self, pluginsManager):
        pluginsManager.setObjectName("pluginsManager")
        pluginsManager.resize(673, 710)
        self.verticalLayout = qt_abstraction.QVBoxLayout(pluginsManager)
        self.verticalLayout.setSpacing(4)
        self.verticalLayout.setContentsMargins(4, 4, 4, 4)
        self.verticalLayout.setObjectName("verticalLayout")
        self.horizontalLayout_7 = qt_abstraction.QHBoxLayout()
        self.horizontalLayout_7.setSpacing(2)
        self.horizontalLayout_7.setContentsMargins(10, -1, -1, -1)
        self.horizontalLayout_7.setObjectName("horizontalLayout_7")
        self.label = qt_abstraction.QLabel(pluginsManager)
        self.label.setLayoutDirection(qt_abstraction.Qt.LeftToRight)
        self.label.setAlignment(qt_abstraction.Qt.AlignRight|qt_abstraction.Qt.AlignTrailing|qt_abstraction.Qt.AlignVCenter)
        self.label.setObjectName("label")
        self.horizontalLayout_7.addWidget(self.label)
        self.lineEditPluginsSettings = qt_abstraction.QLineEdit(pluginsManager)
        self.lineEditPluginsSettings.setObjectName("lineEditPluginsSettings")
        self.horizontalLayout_7.addWidget(self.lineEditPluginsSettings)
        self.pushButtonSelectPluginsSettings = qt_abstraction.QPushButton(pluginsManager)
        self.pushButtonSelectPluginsSettings.setObjectName("pushButtonSelectPluginsSettings")
        self.horizontalLayout_7.addWidget(self.pushButtonSelectPluginsSettings)
        self.verticalLayout.addLayout(self.horizontalLayout_7)
        self.splitter = qt_abstraction.QSplitter(pluginsManager)
        self.splitter.setOrientation(qt_abstraction.Qt.Vertical)
        self.splitter.setObjectName("splitter")
        self.groupBoxRegisteredPlugins = qt_abstraction.QGroupBox(self.splitter)
        self.groupBoxRegisteredPlugins.setMaximumSize(qt_abstraction.QSize(16777215, 281))
        self.groupBoxRegisteredPlugins.setObjectName("groupBoxRegisteredPlugins")
        self.verticalLayout_3 = qt_abstraction.QVBoxLayout(self.groupBoxRegisteredPlugins)
        self.verticalLayout_3.setSpacing(2)
        self.verticalLayout_3.setContentsMargins(4, 4, 4, 4)
        self.verticalLayout_3.setObjectName("verticalLayout_3")
        self.treeWidgetRegisteredPlugins = qt_abstraction.QTreeWidget(self.groupBoxRegisteredPlugins)
        self.treeWidgetRegisteredPlugins.setObjectName("treeWidgetRegisteredPlugins")
        self.verticalLayout_3.addWidget(self.treeWidgetRegisteredPlugins)
        self.groupBoxPlugins = qt_abstraction.QGroupBox(self.splitter)
        self.groupBoxPlugins.setObjectName("groupBoxPlugins")
        self.verticalLayout_4 = qt_abstraction.QVBoxLayout(self.groupBoxPlugins)
        self.verticalLayout_4.setSpacing(2)
        self.verticalLayout_4.setContentsMargins(2, 2, 2, 2)
        self.verticalLayout_4.setObjectName("verticalLayout_4")
        self.verticalLayout.addWidget(self.splitter)

        self.retranslateUi(pluginsManager)
        qt_abstraction.QMetaObject.connectSlotsByName(pluginsManager)

    def retranslateUi(self, pluginsManager):
        pluginsManager.setWindowTitle(qt_abstraction.QApplication.translate("pluginsManager", "Ubisoft | Plug-ins Manager 1.0", None))
        self.label.setText(qt_abstraction.QApplication.translate("pluginsManager", "Plug-ins settings:", None))
        self.pushButtonSelectPluginsSettings.setText(qt_abstraction.QApplication.translate("pluginsManager", "Open", None))
        self.groupBoxRegisteredPlugins.setTitle(qt_abstraction.QApplication.translate("pluginsManager", "Registered plug-ins", None))
        self.treeWidgetRegisteredPlugins.headerItem().setText(0, qt_abstraction.QApplication.translate("pluginsManager", "Name", None))
        self.treeWidgetRegisteredPlugins.headerItem().setText(1, qt_abstraction.QApplication.translate("pluginsManager", "Loaded", None))
        self.treeWidgetRegisteredPlugins.headerItem().setText(2, qt_abstraction.QApplication.translate("pluginsManager", "Description", None))
        self.groupBoxPlugins.setTitle(qt_abstraction.QApplication.translate("pluginsManager", "Plug-ins", None))

