"""Create Nulls Ui Module."""
from smks_core.utils.python import logging_tools
from qtpy import QtWidgets
from smks_core.utils.python import list_tools
from smks_core.utils.maya import selection
from smks_core.utils.maya import exceptions
from smks_core.rigging import rig_tools
from supa.lib.py_tools.qt import decorators, smart_widgets as sw


SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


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
            (self._create_nulls, 'transform'),
            (self._create_cancel_nulls, 'cancel_transform'))
        for callback, icon_name in settings:
            button = sw.SmartButton(callback, sw.SmartIcon(icon_name))
            h_layout.addWidget(button)

        main_layout.addLayout(h_layout)

        self.setLayout(main_layout)

    @property
    def selected_transforms(self):
        if not selection.get_selected_transforms():
            raise exceptions.SelectionError('Please select transforms first.')
        return selection.get_selected_transforms()

    @decorators.notify_user
    def _create_nulls(self):
        """Create nulls above selected transforms."""
        selected_transforms = self.selected_transforms
        nulls = rig_tools.add_nulls(selected_transforms)
        LOGGER.info("Created {} null{} from {} selected transforms.".format(
            len(nulls), list_tools.plural(nulls), len(selected_transforms)))
        selection.select_items(selected_transforms)

    @decorators.notify_user
    def _create_cancel_nulls(self):
        """
        Create cancel nulls, that nullifies the item's transformation above
        selected transforms.
        """
        selected_transforms = self.selected_transforms
        nulls = rig_tools.add_cancel_nulls(selected_transforms)
        LOGGER.info(
            "Created {} cancel_null{} from {} selected_transforms".format(
                len(nulls), list_tools.plural(nulls),
                len(selected_transforms)))
        selection.select_items(selected_transforms)
