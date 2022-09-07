import sys, inspect

from qtpy import QtWidgets, QtGui, QtCore


class animUI_widget_dev(QtWidgets.QWidget):

    def build(self):
        ## CLEAN modules
        init_modules = list(sys.modules.keys())
        for m in init_modules:
            if 'animUI' in m and not m == 'animUI_TDview_dev':
                del (sys.modules[m])
                print('Delete module ', m)

        ## Source filepath
        filePath = inspect.getsourcefile(lambda: 0)
        clnName = filePath.replace('\\', '/')
        aui_Path = clnName.replace('/animUI_TDview_dev.py', '')
        if not aui_Path in sys.path:
            sys.path.append(aui_Path)
        # sys.path.append(aui_Path)
        from . import \
            animUI_window.animUI_window_lib.animUI_mainWidget
        as animUI_mainWidget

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
        ## OPEN UI
        print('\n#####----------- ANIM UI v3.0 -----------#####')
        print('#\n# animUI_Path : ', aui_Path)
        print('# Openning Anim UI window...\n#')

        wid_main    = animUI_mainWidget.animUI_mainWidget(self, '')
        layout_main.addWidget(wid_main)

        print('#\n#\n#####---- Openning Anim UI  >>  DONE ----#####')