"""Create Nulls Ui Module."""
import logging
from qtpy import QtWidgets
from smks_core.utils.python import list_tools
from smks_core.utils.maya import selection
from smks_core.rigging import rig_tools
from supa.lib.py_tools.qt import decorators, smart_widgets as sw


SPACE = ' ' * 4


class CreateNullsUi(QtWidgets.QWidget):
    """Create Nulls."""

    def __init__(self, model=None, parent=None):
        """Constructor."""
        super(CreateNullsUi, self).__init__(parent=parent)

        # Qt ------------------------------------------------------------------
        main_layout = QtWidgets.QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        h_layout = QtWidgets.QHBoxLayout()
        h_layout.setContentsMargins(0, 0, 0, 0)
        # main_layout.setSpacing(0)

        settings = (
            (self.create_nulls, 'transform'),
            (self.create_cancel_nulls, 'cancel_transform'))
        for callback, icon_name in settings:
            button = sw.SmartButton(callback, sw.SmartIcon(icon_name))
            h_layout.addWidget(button)

        main_layout.addLayout(h_layout)

        self.setLayout(main_layout)

    @property
    def selected_transforms(self):
        if not selection.get_selected_transforms():
            raise RuntimeError('Please select transforms first.')
        return selection.get_selected_transforms()

    @decorators.notify_user
    def create_nulls(self):
        """Create nulls above selected transforms."""
        nulls = rig_tools.add_nulls(self.selected_transforms)
        logging.info("Created '{}' null{}".format(
            len(nulls), 's' * len(nulls) > 1))
        selection.select_items(self.selected_transforms)

    @decorators.notify_user
    def create_cancel_nulls(self):
        """
        Create cancel nulls, that nullifies the item's transformation above
        selected transforms.
        """
        selected_transforms = self.selected_transforms
        nulls = rig_tools.add_cancel_nulls(selected_transforms)
        logging.info("Created '{}' cancel_null{}".format(
            len(nulls), list_tools.plural(nulls)))
        selection.select_items(selected_transforms)
