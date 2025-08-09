from qtpy import QtGui, QtWidgets
from maya_tools.supa.lib.py_tools.spl import parameters
from maya_tools.supa.lib.py_tools.spl import error_popup_dialog

# from qtpy import QtCore
# import sys
# import os

# from spl_window.spl_utilities_lib.parameters \
# import parameters as var

# def import_commands():
#     this_path = os.path.dirname(__file__)
#     toReplace = '%s\spl_window\spl_window_lib' % (var().spl_name,)
#     path_snap = this_path.replace(toReplace, '')
#     if not path_snap in sys.path:
#         sys.path.append(path_snap)
# import_commands()

# import utilities_lib.window_utilities.UI_premade.error_popup_dialog \
# as error_popup_dialog

# reload(error_popup_dialog)


class spl_updateAnim_dialog(QtWidgets.QDialog):
    def __init__(self, parent, filepath, timeline_file):
        self.var = parameters.parameters()
        self.parent = parent
        self.filepath = filepath
        self.timeline = timeline_file

        super(spl_updateAnim_dialog, self).__init__(parent)
        self.w = 300
        self.h = 100
        self.setWindowTitle("Supa Pose Library - Update ANIM")
        self.resize(self.w, self.h)

        self.layout_main = QtWidgets.QVBoxLayout(self)

        layout_timeline = QtWidgets.QHBoxLayout()
        layout_btn = QtWidgets.QHBoxLayout()

        self.line_start = self.create_dsbox()
        self.line_end = self.create_dsbox()

        self.btn_update = QtWidgets.QPushButton('UPDATE')
        self.btn_cancel = QtWidgets.QPushButton('CANCEL')

        layout_timeline.addWidget(self.line_start)
        layout_timeline.addWidget(self.line_end)

        layout_btn.addWidget(self.btn_update)
        layout_btn.addWidget(self.btn_cancel)

        self.layout_main.addLayout(layout_timeline)
        self.layout_main.addLayout(layout_btn)

        self.set_timeline_file()
        self.btn_update.clicked.connect(self.update_anim)
        self.btn_cancel.clicked.connect(self.close)

    def set_timeline_file(self):
        self.line_start.setValue(self.timeline[0])
        self.line_end.setValue(self.timeline[1])

    def get_timeline(self):
        start = self.line_start.value()
        end = self.line_end.value()

        return [start, end]

    def update_anim(self):
        timeline = self.get_timeline()

        if timeline[0] > timeline[1] or timeline[0] == timeline[1]:
            dial = error_popup_dialog.error_dialog(
                self, '\nSTART frame must be inferior to END frame !!\n')
            dial.show()
            return
        else:
            self.accept()

    def create_dsbox(self):
        line = QtWidgets.QDoubleSpinBox()
        line.setDecimals(1)
        line.setSingleStep(1)
        return line
