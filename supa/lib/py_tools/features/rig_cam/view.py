from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCDialog
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCWidget
from qtpy import QtCore, QtWidgets
from smks_core.utils.maya import selection

from supa.lib.py_tools.qt.smart_widgets import SmartButton
from smks_core.utils.python.properties import ctrl_property
from smks_core.logging import LOGGER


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


class RigCamDialog(AbstractMVCDialog):
    ui_name = 'Rig Cam Dialog'
    icon_name = 'rig_cam_dialog'

    def __init__(self, *args, **kwargs):
        super(RigCamDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = RigCamWidget()
        self.layout().addWidget(self.widget)


class RigCamWidget(AbstractMVCWidget):

    def __init__(self, cams=None, parent=None):
        super(RigCamWidget, self).__init__(parent=parent)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        # self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
        # self.icon = sw.SmartIcon('rig_cam')
        # self.setWindowIcon(self.icon)

        self.add_aim_check_box = QtWidgets.QCheckBox('Add Aim')
        self.button = SmartButton()

        self.layout().addWidget(self.add_aim_check_box)
        self.layout().addWidget(self.button)

    add_aim = ctrl_property('add_aim')

    def _set_add_aim_state(self, state):
        self.controller.add_aim = state
        LOGGER.info('self.add_aim: {}'.format(self.add_aim))

    @property
    def selected_cameras(self):
        return selection.get_selected_items_of_type('camera')

    def set_controller(self, controller):
        super(RigCamWidget, self).set_controller(controller)
        self.add_aim_check_box.stateChanged.connect(self._set_add_aim_state)
        self.button.subscribe(self.controller.rig_cams)
