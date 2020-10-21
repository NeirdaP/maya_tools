# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'D:\LLC2\DEV\LLCProductionDev2.5\common\UI\collapsableGroup.ui'
#
# Created: Mon May  4 18:23:31 2015
#      by: PyQt5 UI code generator 5.2.1
#
# WARNING! All changes made in this file will be lost!

from uas.common.ui.qt_abstraction import QVBoxLayout, QHBoxLayout, QWidget, QToolButton, QSizePolicy, Qt, QMetaObject, QCoreApplication

class Ui_Form(object):
    def setupUi(self, Form):
        Form.setObjectName("Form")
        self.verticalLayout = QVBoxLayout(Form)
        self.verticalLayout.setSpacing(0)
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout.setObjectName("verticalLayout")
        self._widget = QWidget(Form)
        self._widget.setObjectName("_widget")
        self.horizontalLayout = QHBoxLayout(self._widget)
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout.setObjectName("horizontalLayout")
        self.expand = QToolButton(self._widget)
        self.expand.setCheckable(True)
        self.expand.setChecked(True)
        self.expand.setArrowType(Qt.DownArrow)
        self.expand.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.expand.setObjectName("expand")
        self.horizontalLayout.addWidget(self.expand)
        self.verticalLayout.addWidget(self._widget)
        self.holder = QWidget(Form)
        sizePolicy = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(1)
        sizePolicy.setHeightForWidth(self.holder.sizePolicy().hasHeightForWidth())
        self.holder.setSizePolicy(sizePolicy)
        self.holder.setObjectName("holder")
        self.verticalLayout.addWidget(self.holder)

        self.retranslateUi(Form)
        self.expand.toggled['bool'].connect(self.holder.hide)
        QMetaObject.connectSlotsByName(Form)

    def retranslateUi(self, Form):
        _translate = QCoreApplication.translate
        Form.setWindowTitle(_translate("Form", "Form"))
        self.expand.setText(_translate("Form", "..."))

