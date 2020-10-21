# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'D:/workspace/LLCProductionDev/Maya/Scripts/common/rigFacial/ui/listControlGroups.ui'
#
# Created: Fri Feb 05 19:05:15 2016
#      by: pyside-uic 0.2.14 running on PySide 1.1.1
#
# WARNING! All changes made in this file will be lost!

from uas.common.ui import qt_abstraction

class Ui_listControlGroups(object):
    def setupUi(self, listControlGroups):
        listControlGroups.setObjectName("listControlGroups")
        listControlGroups.resize(342, 520)
        listControlGroups.setLayoutDirection(qt_abstraction.Qt.RightToLeft)
        listControlGroups.setModal(True)
        self.verticalLayout = qt_abstraction.QVBoxLayout(listControlGroups)
        self.verticalLayout.setSpacing(2)
        self.verticalLayout.setContentsMargins(4, 4, 4, 4)
        self.verticalLayout.setObjectName("verticalLayout")
        self.lineEditFilterCgByName = qt_abstraction.QLineEdit(listControlGroups)
        self.lineEditFilterCgByName.setObjectName("lineEditFilterCgByName")
        self.verticalLayout.addWidget(self.lineEditFilterCgByName)
        self.treeWidgetControlGroups = qt_abstraction.QTreeWidget(listControlGroups)
        self.treeWidgetControlGroups.setContextMenuPolicy(qt_abstraction.Qt.CustomContextMenu)
        self.treeWidgetControlGroups.setLayoutDirection(qt_abstraction.Qt.LeftToRight)
        self.treeWidgetControlGroups.setDragEnabled(False)
        self.treeWidgetControlGroups.setDragDropMode(qt_abstraction.QAbstractItemView.NoDragDrop)
        self.treeWidgetControlGroups.setAlternatingRowColors(True)
        self.treeWidgetControlGroups.setSelectionMode(qt_abstraction.QAbstractItemView.SingleSelection)
        self.treeWidgetControlGroups.setRootIsDecorated(True)
        self.treeWidgetControlGroups.setObjectName("treeWidgetControlGroups")
        self.verticalLayout.addWidget(self.treeWidgetControlGroups)
        self.horizontalLayout = qt_abstraction.QHBoxLayout()
        self.horizontalLayout.setSpacing(2)
        self.horizontalLayout.setObjectName("horizontalLayout")
        self.pushButtonOk = qt_abstraction.QPushButton(listControlGroups)
        self.pushButtonOk.setDefault(True)
        self.pushButtonOk.setObjectName("pushButtonOk")
        self.horizontalLayout.addWidget(self.pushButtonOk)
        self.pushButtonCancel = qt_abstraction.QPushButton(listControlGroups)
        self.pushButtonCancel.setObjectName("pushButtonCancel")
        self.horizontalLayout.addWidget(self.pushButtonCancel)
        self.verticalLayout.addLayout(self.horizontalLayout)

        self.retranslateUi(listControlGroups)
        qt_abstraction.QObject.connect(self.pushButtonOk, qt_abstraction.SIGNAL("clicked()"), listControlGroups.accept)
        qt_abstraction.QObject.connect(self.pushButtonCancel, qt_abstraction.SIGNAL("clicked()"), listControlGroups.reject)
        qt_abstraction.QMetaObject.connectSlotsByName(listControlGroups)

    def retranslateUi(self, listControlGroups):
        listControlGroups.setWindowTitle(qt_abstraction.QApplication.translate("listControlGroups", "Control groups", None, qt_abstraction.QApplication.UnicodeUTF8))
        self.treeWidgetControlGroups.setSortingEnabled(True)
        self.treeWidgetControlGroups.headerItem().setText(0, qt_abstraction.QApplication.translate("listControlGroups", "Control Group", None, qt_abstraction.QApplication.UnicodeUTF8))
        self.treeWidgetControlGroups.headerItem().setText(1, qt_abstraction.QApplication.translate("listControlGroups", "Name", None, qt_abstraction.QApplication.UnicodeUTF8))
        self.pushButtonOk.setText(qt_abstraction.QApplication.translate("listControlGroups", "Ok", None, qt_abstraction.QApplication.UnicodeUTF8))
        self.pushButtonCancel.setText(qt_abstraction.QApplication.translate("listControlGroups", "Cancel", None, qt_abstraction.QApplication.UnicodeUTF8))

