from maya import OpenMayaUI as mui
from qtpy import QtGui, QtWidgets, QtCore
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin
import shiboken
from maya_tools.supa.lib.py_tools.cgirard_utilities import layout
from maya_tools.supa.lib.py_tools.cgirard_utilities import button
# import os
# import sys


# def import_commands():
#     this_path = os.path.dirname(__file__)
#     path   = this_path.replace(
#         '\\UI_premade', '') or this_path.replace('/UI_premade', '')
#     path_toBeSure = path.replace('\\UI_premade', '')
#     if not path_toBeSure in sys.path:
#         sys.path.append(path_toBeSure)
# import_commands()

# import layout
# import button


class buttonOnly_dialog(MayaQWidgetDockableMixin, QtWidgets.QDialog):
    def __init__(self, title, toolName, parent=None):
        self.title = title
        self.toolName = toolName
        self._clean_beforeOpenning()
        super(buttonOnly_dialog, self).__init__(parent)
        self.setObjectName(self.toolName)
        self.setWindowTitle(self.title)
        self.resize(300, 300)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setWindowFlags(QtCore.Qt.Tool)

        self.layout_main = layout.layout().create_qvboxlayout(
            spacing=10, marges=(10, 5, 10, 10), parent=self)

    def add_button(self, title, cmd):
        btn = button.button().create_button(title)
        self.layout_main.addWidget(btn)
        btn.clicked.connect(cmd)
        return btn

    def add_multiButtons(self, layout='V', dict_btn=None):
        if not layout and not dict_btn:
            return
        lyt = None
        if layout == 'V':
            lyt = QtWidgets.QVBoxLayout()
        elif layout == 'H':
            lyt = QtWidgets.QHBoxLayout()
        self.layout_main.addLayout(lyt)

        for lbl, cmd in list(dict_btn.items()):
            btn = self.add_button(lbl, cmd)
            lyt.addWidget(btn)

    def add_multiButtons_ordered(
            self, layout='V', list_label=None, list_cmd=None):
        if not layout and not list_label:
            return
        if not len(list_label) == len(list_cmd):
            print (
                'List labels and list commands do not have the same number'
                ' of arguments'
            )
            return

        lyt = None
        if layout == 'V':
            lyt = QtWidgets.QVBoxLayout()
        elif layout == 'H':
            lyt = QtWidgets.QHBoxLayout()
        self.layout_main.addLayout(lyt)

        for i in range(len(list_label)):
            btn = self.add_button(list_label[i], list_cmd[i])
            lyt.addWidget(btn)

    def create_separator(self):
        sep = QtWidgets.QFrame()
        sep.setFrameShape(QtWidgets.QFrame.HLine)
        sep.setFrameShadow(QtWidgets.QFrame.Sunken)
        return sep

    def add_separator(self):
        self.layout_main.addWidget(self.create_separator())

    def add_title(self, label):
        self.layout_main.addWidget(QtWidgets.QLabel(label))

    def add_allButtons(self, data_wid):
        for wid in data_wid:
            data = data_wid[wid]
            type = data['type']
            if type == 'separator':
                self.add_separator()
            elif type == 'title':
                self.add_title(data['title'])
            elif type == 'button':
                self.add_button(data['title'], data['command'])

    def add_space(self):
        label = QtWidgets.QLabel('')
        label.setFixedHeight(25)
        self.layout_main.addWidget(label)

    def set_widColor(self, wid, color, letterColor):
        color_rgb = str(color[0]) + ', ' + str(color[1]) + ', ' + str(color[2])
        wid.setStyleSheet(
            "background-color: rgb(" +
            color_rgb +
            "); color:" +
            letterColor +
            ";"
        )

    def _clean_beforeOpenning(self):
        mayaMainWindowPtr = mui.MQtUtil.mainWindow()
        mayaMainWindow = shiboken.wrapInstance(
            int(mayaMainWindowPtr), QtWidgets.QMainWindow)

        for obj in mayaMainWindow.children():
            try:
                if obj.objectName() == self.toolName:
                    print(('Deleting instance {0}'.format(obj)))
                    obj.setParent(None)
                    obj.close()
            except Exception:
                pass
