from qtpy import QtWidgets, QtGui, QtCore

from . import rigTest_widget

class rigTest_TDView(QtWidgets):
    def build(self):
        layout_main = QtWidgets.QVBoxLayout()
        layout_main.setContentsMargins(0,0,0,0)
        self.setLayout(layout_main)

        left_spacer, right_spacer = QtWidgets.QWidget(), QtWidgets.QWidget()
        left_spacer.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        right_spacer.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)

        self.toolbar.setFixedHeight(30)
        self.toolbar.addWidget(left_spacer)
        self.toolbar.addWidget(QtWidgets.QLabel('RigTest - Warning and commentary'))
        self.toolbar.addWidget(right_spacer)
        # --------------------------------------------------------
        ## OPEN UI
        print('Openning RigTest_dial for warning and comment')

        wid_main    = rigTest_widget.rigTest_widget()
        layout_main.addWidget(wid_main)

        print('#\n#\n#####---- Openning RigTest_Warning/Commentary  >>  DONE ----#####')