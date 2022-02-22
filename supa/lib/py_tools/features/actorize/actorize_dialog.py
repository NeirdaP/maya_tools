"""Actorize tool user interface."""
from qtpy import QtCore, QtWidgets
from smks_core.utils.maya import selection
from smks_core.utils.maya import display
from smks_core.logging import LOGGER
from smks_core.rigging import actor
from smks_core.rigging import naming
# from supa.lib.py_tools.qt.dialogs import MayaDockableDialog

DEFAULT_NAMING_CONVENTION = naming.DEFAULT_NAMING_CONVENTION


class SelectionError(Exception):
    """."""

    def __init__(self, message):
        """."""
        super(SelectionError, self).__init__(message)


class ActorizeDialog(QtWidgets.QDialog):
    """Actorize Interface class."""

    def __init__(self, items=[], parent=None):
        """Constructor."""
        super(ActorizeDialog, self).__init__(parent=parent)

        # self.hair = 0
        # self.clothes = 0

        self.setWindowFlags(QtCore.Qt.FramelessWindowHint)

        self.setLayout(QtWidgets.QVBoxLayout())

        self.items = items

        plural = ''
        if len(self.items) > 1:
            plural = 's'

        # Rigging Label -------------------------------------------------------
        rigging_layout = QtWidgets.QHBoxLayout()

        rigging_label = QtWidgets.QLabel('Actorizing')
        rigging_label.setStyleSheet('QLabel {font: bold}')

        amount_label = QtWidgets.QLabel(str(len(self.items)))
        amount_label.setStyleSheet('QLabel {color: yellow; font: bold}')

        sel_cam_label = QtWidgets.QLabel('selected item{}'.format(plural))
        sel_cam_label.setStyleSheet('QLabel {font: bold}')

        rigging_layout.addStretch()
        rigging_layout.addWidget(rigging_label)
        rigging_layout.addWidget(amount_label)
        rigging_layout.addWidget(sel_cam_label)
        rigging_layout.addStretch()
        # ----------------------------------------------------------------------

        group_box = QtWidgets.QGroupBox('Options')
        group_box.setLayout(QtWidgets.QVBoxLayout())
        self.layout().addWidget(group_box)

        self.add_fly_checkbox = QtWidgets.QCheckBox('add fly_anim')
        self.add_msh_grp_checkbox = QtWidgets.QCheckBox('add msh_grp')
        self.add_root_grp_checkbox = QtWidgets.QCheckBox('add root_grp')
        self.add_bksn_set_checkbox = QtWidgets.QCheckBox('add BKSN set')
        self.add_vray_attr_checkbox = QtWidgets.QCheckBox('add V Ray attr')
        self.add_anim_grp_checkbox = QtWidgets.QCheckBox('add anim_grp')
        self.raise_error_checkbox = QtWidgets.QCheckBox('raise error')

        group_box.layout().addWidget(self.add_fly_checkbox)
        group_box.layout().addWidget(self.add_msh_grp_checkbox)
        group_box.layout().addWidget(self.add_root_grp_checkbox)
        group_box.layout().addWidget(self.add_bksn_set_checkbox)
        group_box.layout().addWidget(self.add_anim_grp_checkbox)
        group_box.layout().addWidget(self.raise_error_checkbox)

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
        ok_button.clicked.connect(self._ok)

        cancel_button = QtWidgets.QPushButton('Cancel')
        cancel_button.setStyleSheet(
            'QPushButton {background-color: red; font: bold}')
        cancel_button.clicked.connect(self.reject)

        buttons_layout.addWidget(ok_button)
        buttons_layout.addWidget(cancel_button)
        # ----------------------------------------------------------------------

        self.layout().addLayout(rigging_layout)

        self.layout().addWidget(continue_label)
        self.layout().addLayout(buttons_layout)

    @property
    def add_fly(self):
        return self.add_fly_checkbox.isChecked()

    @property
    def add_msh_grp(self):
        return self.add_msh_grp_checkbox.isChecked()

    @property
    def add_root_grp(self):
        return self.add_root_grp_checkbox.isChecked()

    @property
    def add_bksn_grp(self):
        return self.add_bksn_set_checkbox.isChecked()

    @property
    def add_vray_attr(self):
        return self.add_vray_attr_checkbox.isChecked()

    @property
    def add_anim_grp(self):
        return self.add_anim_grp_checkbox.isChecked()

    @property
    def raise_error(self):
        return self.raise_error_checkbox.isChecked()

    @property
    def size_setting(self):
        """
        :return: Size scale value (-1 for auto size)
        :rtype: int"""
        return -1

    def _ok(self):
        """Return result."""
        try:
            actor.actorize(
                items=self.items,
                size=self.size_setting,
                add_fly=self.add_fly,
                add_msh_grp=self.add_msh_grp,
                add_root_grp=self.add_root_grp,
                add_bksn=self.add_bksn_grp,
                add_vray_attr=self.add_vray_attr,
                add_anim_grp=self.add_anim_grp,
                raise_error=self.raise_error,
                naming_convention=DEFAULT_NAMING_CONVENTION
            )
            display.message('Succesfully actorized {} item{}.'.format(
                len(self.items), 's' * len(self.items) > 1))
        except Exception as e:
            LOGGER.error(str(e))
            display.message(str(e))
            raise e
        finally:
            self.accept()


def run():
    """Actorize Window Run function."""
    selected_transforms = selection.get_selected_transforms()
    if not selected_transforms:
        raise SelectionError(
            'Please select at least one transform with a child geometry '
            'first.')
    cam_dialog = ActorizeDialog(items=selected_transforms)
    user_choice = cam_dialog.exec_()
    LOGGER.info('user_choice: {}'.format(user_choice))
