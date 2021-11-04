from smks_core.utils.python import logging_tools
from qtpy import QtCore, QtWidgets
from smks_core.utils.maya import selection
from smks_core.rigging import cam
from smks_core.pipe import kabaret_tools as kbt
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import decorators, smart_widgets as sw

LOGGER = logging_tools.get_smks_core_logger()


class ConfirmDialog(QtWidgets.QDialog):
    def __init__(self, cams=None, parent=None):
        super(ConfirmDialog, self).__init__(parent=parent)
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
        warning_label.setStyleSheet('QLabel {color: orange; font: bold}')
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
            'QPushButton {background-color: orange; font: bold}')
        cancel_button.clicked.connect(self.reject)

        buttons_layout.addWidget(ok_button)
        buttons_layout.addWidget(cancel_button)
        # ----------------------------------------------------------------------

        layout.addLayout(rigging_layout)
        layout.addWidget(warning_label)
        layout.addWidget(continue_label)
        layout.addLayout(buttons_layout)

        self.setLayout(layout)

    @property
    def add_aim(self):
        return self.add_aim_check_box.isChecked()


class RigCamDialog(MayaDockableDialog):
    ui_name = 'Rig Cam'

    def __init__(self, cams=None, parent=None):
        super(RigCamDialog, self).__init__(parent=parent)
        # self.setWindowFlags(QtCore.Qt.FramelessWindowHint)

        self.icon = sw.SmartIcon('rig_cam')
        self.setWindowIcon(self.icon)

        layout = QtWidgets.QVBoxLayout()

        # Add Aim Check Box ---------------------------------------------------
        self.add_aim_check_box = QtWidgets.QCheckBox('Add Aim')
        # ----------------------------------------------------------------------

        btn = sw.SmartButton(callback=self._rig_cams, icon=self.icon)

        layout.addWidget(self.add_aim_check_box)
        layout.addWidget(btn)

        self.setLayout(layout)

    @property
    def add_aim(self):
        return self.add_aim_check_box.isChecked()

    @property
    def selected_cameras(self):
        return selection.get_selected_items_of_type('camera')

    @decorators.notify_user
    def _rig_cams(self):
        cam_dialog = ConfirmDialog(self.selected_cameras)
        if cam_dialog.exec_():
            print 'rigging cams...'
            cam.rig_cams(
                asset=kbt.get_asset(), cams=self.selected_cameras,
                aim_system=self.add_aim)
            LOGGER.debug('Succesfully created Cam Rig.')
