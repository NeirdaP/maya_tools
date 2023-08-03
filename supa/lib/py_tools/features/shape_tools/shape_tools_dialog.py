from qtpy import QtWidgets

from smks_core.logging import LOGGER

from smks_core.utils.maya import selection
from smks_core.utils.maya import shapes

from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.widgets import curve_script_ui


class ShapeToolsDialog(MayaDockableDialog):
    ui_name = 'Shape_Tools_Dialog'

    def __init__(self, *args, **kwargs):
        super(ShapeToolsDialog, self).__init__(*args, **kwargs)
        self._controller = None

        layout = QtWidgets.QVBoxLayout()

        self.curve_script_ui = curve_script_ui.CurveScriptUi()

        select_ghost_shapes_button = sw.SmartButton(
            callback=self._select_ghost_shapes, icon=sw.SmartIcon('ghost'))
        layout.addWidget(self.curve_script_ui)
        layout.addWidget(select_ghost_shapes_button)
        layout.addStretch(1)

        self.setLayout(layout)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    def set_controller(self, controller):
        self._controller = controller
        self.curve_script_ui.set_controller(self.controller)

    @property
    def selected_items(self):
        return self.controller.selected_items

    def _select_ghost_shapes(self):
        if not self.selected_items:
            raise RuntimeError('Please select items')
        ghost_shapes = shapes.get_items_ghost_shapes(self.selected_items)
        LOGGER.info('Found {} ghost shapes.'.format(len(ghost_shapes)))
        if ghost_shapes:
            LOGGER.info(
                'Selecting the {} found ghost shapes.'
                .format(len(ghost_shapes)))
            selection.select_items(ghost_shapes)
