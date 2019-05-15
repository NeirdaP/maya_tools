from smks_studio.client.td_view import TDTool, QtGui, QtCore

import rigTest_widget
reload(rigTest_widget)

class rigTest_TDView(TDTool):
    def build(self):
        layout_main = QtGui.QVBoxLayout()
        layout_main.setContentsMargins(0,0,0,0)
        self.setLayout(layout_main)

        left_spacer, right_spacer = QtGui.QWidget(), QtGui.QWidget()
        left_spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
        right_spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)

        self.toolbar.setFixedHeight(30)
        self.toolbar.addWidget(left_spacer)
        self.toolbar.addWidget(QtGui.QLabel('RigTest - Warning and commentary'))
        self.toolbar.addWidget(right_spacer)
        # --------------------------------------------------------
        ## OPEN UI
        print 'Openning RigTest_dial for warning and comment'

        wid_main    = rigTest_widget.rigTest_widget()
        layout_main.addWidget(wid_main)

        print '#\n#\n#####---- Openning RigTest_Warning/Commentary  >>  DONE ----#####'