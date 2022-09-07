import sys, inspect

from qtpy import QtWidgets, QtGui, QtCore

from .animUI_window.animUI_window_lib.animUI_mainWidget import animUI_mainWidget


class animUI_widget(QtWidgets.QWidget):
    def build(self):
        layout_main = QtWidgets.QVBoxLayout()
        layout_main.setContentsMargins(0,0,0,0)
        self.setLayout(layout_main)

        left_spacer, right_spacer = QtWidgets.QWidget(), QtWidgets.QWidget()
        left_spacer.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        right_spacer.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)

        self.toolbar.setFixedHeight(30)
        self.toolbar.addWidget(left_spacer)
        self.toolbar.addWidget(QtWidgets.QLabel('ANIM UI  -  Minuscule'))
        self.toolbar.addWidget(right_spacer)
        # ---------------------------------------------------------
        ## Filepath
        filePath = inspect.getsourcefile(lambda: 0)
        clnName  = filePath.replace('\\', '/')
        aui_Path = clnName.replace('/animUI_call.py', '')
        if not aui_Path in sys.path:
            sys.path.append(aui_Path)
        ## OPEN UI

        wid_main    = animUI_mainWidget(self, '')
        layout_main.addWidget(wid_main)

