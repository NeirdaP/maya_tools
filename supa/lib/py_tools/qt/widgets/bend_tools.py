"""Skin Tools Module."""
# from smks_core.logging import LOGGER
from qtpy import QtWidgets

from smks_core.utils.python.properties import ctrl_property
from smks_core.logging import LOGGER


class BendTools(QtWidgets.QWidget):
    """Skin Tools."""

    ui_name = 'BendTools'

    default_bend_splits = ctrl_property('default_bend_splits')
    selected_joints = ctrl_property('selected_joints')

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super(BendTools, self).__init__(*args, **kwargs)
        self.controller = controller




