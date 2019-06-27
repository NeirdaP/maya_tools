from qtpy import QtCore, QtGui, QtWidgets

from ..animUI_utilities_lib.animUI_windowUtilities import animUI_windowUtilities as wut
from ..animUI_command_lib.animUI_tweenCmds         import animUI_tweenCmds       as tweenCmds


class animUI_tweenWidget(QtWidgets.QWidget):
    def __init__(self):
        super(animUI_tweenWidget, self).__init__()
        self.layout_main = QtWidgets.QHBoxLayout()
        self.setLayout(self.layout_main)

        self.sBox   = QtWidgets.QDoubleSpinBox()
        self.slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)

    def define_mainLayout(self):
        layout_label   = self.define_labelLayout()
        layout_options = self.define_optionsLayout()
        layout_values   = self.define_valuesLayout()

        self.layout_main.addLayout(layout_label)
        self.layout_main.addLayout(layout_options)
        self.layout_main.addLayout(layout_values)

    def define_labelLayout(self):
        layout = QtWidgets.QVBoxLayout()
        label_selected = QtWidgets.QLabel('Selected')
        label_overshoot = QtWidgets.QLabel('OverShoot')

        layout.addWidget(label_selected)
        layout.addWidget(label_overshoot)

        return layout

    def define_optionsLayout(self):
        layout = QtWidgets.QVBoxLayout()

        wut().set_maxMinValues(self.sBox, 100)
        self.sBox.setValue(0)
        self.sBox.setDecimals(1)
        self.sBox.setFixedWidth(60)

        cBox = QtWidgets.QCheckBox()

        layout.addWidget(self.sBox)
        layout.addWidget(cBox)

        self.sBox.valueChanged.connect(lambda : self.do_tween(self.sBox, self.slider))
        cBox.stateChanged.connect(lambda: self.change_override(cBox))

        return layout

    def define_valuesLayout(self):
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(15,0,10,0)

        wut().set_maxMinValues(self.slider, 100)
        self.slider.setValue(0)

        layout_btn = QtWidgets.QHBoxLayout()
        list_btn = [-75, -60, -33, 0, 33, 60, 75]

        layout_btn.addStretch(0)
        for i in range(len(list_btn)):
            btn = wut().create_buttonSized('', 30, 15)
            wut().set_buttonBKGColor(btn, [170, 170, 170], 'black')
            layout_btn.addWidget(btn)
            layout_btn.addStretch(0)
            btn.clicked.connect(lambda valI=i, val=list_btn[i]: self.set_valueOnBox(val))

        layout.addWidget(self.slider)
        layout.addLayout(layout_btn)

        self.slider.valueChanged.connect(lambda: self.do_tween(self.slider, self.sBox))
        return layout

    def change_override(self, checkbox):
        state = wut().get_checkBoxState(checkbox)
        value = 100
        if state == 1:
            value = 150
        wut().set_maxMinValues(self.sBox, value)
        wut().set_maxMinValues(self.slider, value)

    def set_valueOnBox(self, value):
        self.sBox.setValue(value)

    def do_tween(self, wid1, wid2):
        wut().set_valueFromWid(wid1, wid2)
        value = (wid1.value() + 100) * 0.5 * 0.01
        tweenCmds().checkSel(value)