import sys, inspect

from smks_studio.client.td_view import TDTool, QtGui, QtCore

from animUI_window.animUI_window_lib.animUI_mainWidget import animUI_mainWidget

class animUI_widget(TDTool):
    def build(self):
        layout_main = QtGui.QVBoxLayout()
        layout_main.setContentsMargins(0,0,0,0)
        self.setLayout(layout_main)

        left_spacer, right_spacer = QtGui.QWidget(), QtGui.QWidget()
        left_spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
        right_spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)

        self.toolbar.setFixedHeight(30)
        self.toolbar.addWidget(left_spacer)
        self.toolbar.addWidget(QtGui.QLabel('ANIM UI  -  Minuscule'))
        self.toolbar.addWidget(right_spacer)
        # ---------------------------------------------------------
        ## Filepath
        filePath = inspect.getsourcefile(lambda: 0)
        clnName  = filePath.replace('\\', '/')
        aui_Path = clnName.replace('/animUI_call.py', '')
        if not aui_Path in sys.path:
            sys.path.append(aui_Path)
        ## OPEN UI
        print '\n#####----------- ANIM UI Minuscule -----------#####'
        print '#\n# animUI_Path : ', aui_Path
        print '# Openning Anim UI window...\n#'

        wid_main    = animUI_mainWidget(self, '')
        layout_main.addWidget(wid_main)

        print '#\n#\n#####---- Openning Anim UI  >>  DONE ----#####'