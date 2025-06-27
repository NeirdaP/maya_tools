from qtpy.QtCore import Qt, Signal
from qtpy.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                            QPushButton, QCheckBox)

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.python.object_types import check_type
from smks_core.src.python.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget
from smks_core.src.qt.widgets.buttons.round_buttons import GreenButton

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class ConfirmDialog(QDialog):

    def __init__(self, cams=None, parent=None):
        super().__init__(parent=parent)
        self.setWindowFlags(Qt.FramelessWindowHint)

        layout = QVBoxLayout()

        plural = ''
        if len(cams) > 1:
            plural = 's'

        # Rigging Label -------------------------------------------------------
        rigging_layout = QHBoxLayout()

        rigging_label = QLabel('Rigging')
        rigging_label.setStyleSheet('QLabel {font: bold}')

        amount_label = QLabel(str(len(cams)))
        amount_label.setStyleSheet('QLabel {color: yellow; font: bold}')

        sel_cam_label = QLabel('selected camera{}'.format(plural))
        sel_cam_label.setStyleSheet('QLabel {font: bold}')

        rigging_layout.addStretch()
        rigging_layout.addWidget(rigging_label)
        rigging_layout.addWidget(amount_label)
        rigging_layout.addWidget(sel_cam_label)
        rigging_layout.addStretch()
        # ---------------------------------------------------------------------

        warning_label = QLabel('\nAll animation on the following channels '
                               'will be lost:\n- Translate\n- Rotate\n- Scale')
        warning_label.setStyleSheet('QLabel {color: orange; font: bold}')
        # ---------------------------------------------------------------------

        # Continue Label ------------------------------------------------------
        continue_label = QLabel('Do you wish to continue?')
        continue_label.setStyleSheet('QLabel {color: orange; font: bold}')
        continue_label.setAlignment(Qt.AlignCenter)
        # ---------------------------------------------------------------------

        # Buttons Layout ------------------------------------------------------
        buttons_layout = QHBoxLayout()

        ok_button = QPushButton(text='Ok', parent=self)
        ok_button.setStyleSheet(
            'QPushButton {background-color: green; font: bold}')
        ok_button.clicked.connect(self.accept)

        cancel_button = QPushButton(text='Cancel', parent=self)
        cancel_button.setStyleSheet(
            'QPushButton {background-color: orange; font: bold}')
        cancel_button.clicked.connect(self.reject)

        buttons_layout.addWidget(ok_button)
        buttons_layout.addWidget(cancel_button)
        # ---------------------------------------------------------------------

        layout.addLayout(rigging_layout)
        layout.addWidget(warning_label)
        layout.addWidget(continue_label)
        layout.addLayout(buttons_layout)

        self.setLayout(layout)

    @property
    def add_aim(self):
        return self.add_aim_check_box.isChecked()


class RigCamMayaWidget(MayaWidget):
    ui_name = 'Rig Cam Dialog'
    icon_name = 'rig_cam_dialog'

    add_aim_changed = Signal(bool)
    rig_cams_clicked = Signal()

    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(4, 4, 4, 4)

        self._widget = RigCamWidget()
        connect_child_signals_to_parent_signals(self._widget, self)
        main_layout.addWidget(self._widget)
        self.setLayout(main_layout)

    def set_add_aim_state(self, state: bool):
        self._widget.set_add_aim_state(state)


class RigCamWidget(QWidget):
    add_aim_changed = Signal(bool)
    rig_cams_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        # self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
        # self.icon = sw.SmartIcon('rig_cam')
        # self.setWindowIcon(self.icon)

        options_layout = QHBoxLayout()

        self._add_aim_check_box = QCheckBox('Add Aim')
        self._add_aim_check_box.setToolTip('Add am aim controller to orient '
                                          'the camera through translation.')
        self._add_aim_check_box.stateChanged.connect(self.add_aim_changed.emit)

        options_layout.addStretch()
        options_layout.addWidget(self._add_aim_check_box)
        options_layout.addStretch()

        self._button = GreenButton(icon='rig_cam', text='Rig Cams')
        self._button.setToolTip('Rig one of several selected cameras.')
        self._button.clicked.connect(self.rig_cams_clicked.emit)

        main_layout.addLayout(options_layout)
        main_layout.addWidget(self._button)

        self.setLayout(main_layout)

        self.setMinimumWidth(250)

    def set_add_aim_state(self, state: bool):
        check_type(state, bool, 'state')
        LOGGER.info(f'Setting add_aim state: {state} ...')
        self._add_aim_check_box.setChecked(state)
