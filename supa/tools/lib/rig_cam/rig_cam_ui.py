from qtpy import QtCore, QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import cam
reload(selection)
reload(cam)


class RigCamUi(QtWidgets.QDialog):
    def __init__(self, cams=None, parent=None):
        super(RigCamUi, self).__init__(parent=parent)
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint)

        layout = QtWidgets.QVBoxLayout()

        plural = ''
        if len(cams):
            plural = 's'
        label = QtWidgets.QLabel(
            'Rigging {} selected camera{}.'
            '\nAll animation on their Translate, Rotate and Scale will be lost.'
            '\nDo you wish to continue?'.format(len(cams), plural, cams))
        h_layout = QtWidgets.QHBoxLayout()

        ok_button = QtWidgets.QPushButton('Ok')
        ok_button.clicked.connect(self.accept)

        cancel_button = QtWidgets.QPushButton('Cancel')
        cancel_button.clicked.connect(self.reject)

        h_layout.addWidget(ok_button)
        h_layout.addWidget(cancel_button)

        layout.addWidget(label)
        layout.addLayout(h_layout)

        self.setLayout(layout)


def run():
    selected_cameras = selection.get_selected_items_of_type('camera')

    cam_dialog = RigCamUi(selected_cameras)
    if cam_dialog.exec_():
        print 'rigging cams...'
        cam.rig_cams(cams=selected_cameras)
