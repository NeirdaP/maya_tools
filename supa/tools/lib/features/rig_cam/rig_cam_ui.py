import logging
from qtpy import QtCore, QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import cam
from supa.tools.lib.py_tools.qt.templates import qt_tools
reload(selection)
reload(cam)
reload(qt_tools)


class RigCamUi(QtWidgets.QDialog):
    def __init__(self, cams=None, parent=None):
        super(RigCamUi, self).__init__(parent=parent)
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint)

        layout = QtWidgets.QVBoxLayout()

        plural = ''
        if len(cams) > 1:
            plural = 's'

        # Rigging Label -------------------------------------------------------
        rigging_layout = QtWidgets.QHBoxLayout()

        rigging_label = QtWidgets.QLabel('Rigging')
        rigging_label.setStyleSheet('QLabel {font: bold}')

        amount_label = QtWidgets.QLabel(str(len(cams)))
        amount_label.setStyleSheet('QLabel {color: yellow; font: bold}')

        sel_cam_label = QtWidgets.QLabel('selected camera{}'.format(plural))
        sel_cam_label.setStyleSheet('QLabel {font: bold}')

        rigging_layout.addStretch()
        rigging_layout.addWidget(rigging_label)
        rigging_layout.addWidget(amount_label)
        rigging_layout.addWidget(sel_cam_label)
        rigging_layout.addStretch()
        # ----------------------------------------------------------------------

        warning_label = QtWidgets.QLabel(
            '\nAll animation on the following channels will be lost:\n- '
            'Translate\n- Rotate\n- Scale')
        warning_label.setStyleSheet('QLabel {color: red; font: bold}')
        # ----------------------------------------------------------------------

        # Continue Label ------------------------------------------------------
        continue_label = QtWidgets.QLabel('Do you wish to continue?')
        continue_label.setStyleSheet('QLabel {color: orange; font: bold}')
        continue_label.setAlignment(QtCore.Qt.AlignCenter)
        # ----------------------------------------------------------------------

        # Buttons Layout ------------------------------------------------------
        buttons_layout = QtWidgets.QHBoxLayout()

        ok_button = QtWidgets.QPushButton('Ok')
        ok_button.setStyleSheet(
            'QPushButton {background-color: green; font: bold}')
        ok_button.clicked.connect(self.accept)

        cancel_button = QtWidgets.QPushButton('Cancel')
        cancel_button.setStyleSheet(
            'QPushButton {background-color: red; font: bold}')
        cancel_button.clicked.connect(self.reject)

        buttons_layout.addWidget(ok_button)
        buttons_layout.addWidget(cancel_button)
        # ----------------------------------------------------------------------

        layout.addLayout(rigging_layout)
        layout.addWidget(warning_label)
        layout.addWidget(continue_label)
        layout.addLayout(buttons_layout)

        self.setLayout(layout)


def run():
    selected_cameras = selection.get_selected_items_of_type('camera')

    cam_dialog = RigCamUi(selected_cameras)
    if cam_dialog.exec_():
        print 'rigging cams...'
        cam.rig_cams(cams=selected_cameras)
        logging.info('Succesfully created Cam Rig.')
