# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'D:/workspace/LLCProductionDev/Maya/Scripts/common/rigFacial/ui/sliderGroup.ui'
#
# Created: Mon Mar 21 11:18:13 2016
#      by: pyside-uic 0.2.14 running on PySide 1.1.1
#
# WARNING! All changes made in this file will be lost!

from uas.common.ui.qt_abstraction import *

class Ui_SliderGroup(object):
    def setupUi(self, SliderGroup):
        SliderGroup.setObjectName("SliderGroup")
        SliderGroup.resize(440, 47)
        SliderGroup.setMinimumSize(QSize(0, 47))
        SliderGroup.setMaximumSize(QSize(16777215, 47))
        self.verticalLayout_2 = QVBoxLayout(SliderGroup)
        self.verticalLayout_2.setSpacing(2)
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2.setObjectName("verticalLayout_2")
        self.groupBox = QGroupBox(SliderGroup)
        self.groupBox.setObjectName("groupBox")
        self.verticalLayout = QVBoxLayout(self.groupBox)
        self.verticalLayout.setSpacing(2)
        self.verticalLayout.setContentsMargins(4, 4, 4, 4)
        self.verticalLayout.setObjectName("verticalLayout")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setSpacing(2)
        self.horizontalLayout.setContentsMargins(2, 2, 2, 2)
        self.horizontalLayout.setObjectName("horizontalLayout")
        self.horizontalSlider = QSlider(self.groupBox)
        self.horizontalSlider.setMaximum(100)
        self.horizontalSlider.setProperty("value", 100)
        self.horizontalSlider.setOrientation(Qt.Horizontal)
        self.horizontalSlider.setObjectName("horizontalSlider")
        self.horizontalLayout.addWidget(self.horizontalSlider)
        self.doubleSpinBox = QDoubleSpinBox(self.groupBox)
        self.doubleSpinBox.setLocale(QLocale(QLocale.C, QLocale.AnyCountry))
        self.doubleSpinBox.setFrame(True)
        self.doubleSpinBox.setKeyboardTracking(False)
        self.doubleSpinBox.setDecimals(2)
        self.doubleSpinBox.setMaximum(100.0)
        self.doubleSpinBox.setSingleStep(0.01)
        self.doubleSpinBox.setProperty("value", 100.0)
        self.doubleSpinBox.setObjectName("doubleSpinBox")
        self.horizontalLayout.addWidget(self.doubleSpinBox)
        self.radioButtonAbsolute = QRadioButton(self.groupBox)
        self.radioButtonAbsolute.setChecked(False)
        self.radioButtonAbsolute.setAutoExclusive(True)
        self.radioButtonAbsolute.setObjectName("radioButtonAbsolute")
        self.horizontalLayout.addWidget(self.radioButtonAbsolute)
        self.radioButtonRelatif = QRadioButton(self.groupBox)
        self.radioButtonRelatif.setChecked(True)
        self.radioButtonRelatif.setAutoExclusive(True)
        self.radioButtonRelatif.setObjectName("radioButtonRelatif")
        self.horizontalLayout.addWidget(self.radioButtonRelatif)
        self.verticalLayout.addLayout(self.horizontalLayout)
        self.verticalLayout_2.addWidget(self.groupBox)

        self.retranslateUi(SliderGroup)
        QMetaObject.connectSlotsByName(SliderGroup)

    def retranslateUi(self, SliderGroup):
        SliderGroup.setWindowTitle(QApplication.translate("SliderGroup", "Slider group", None))
        self.groupBox.setTitle(QApplication.translate("SliderGroup", "Global Slider", None))
        self.doubleSpinBox.setSuffix(QApplication.translate("SliderGroup", "%", None))
        self.radioButtonAbsolute.setText(QApplication.translate("SliderGroup", "Absolute", None))
        self.radioButtonRelatif.setText(QApplication.translate("SliderGroup", "Relative", None))

