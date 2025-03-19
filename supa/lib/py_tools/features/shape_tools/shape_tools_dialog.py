from qtpy import QtWidgets

from smks_core.src.logging import LOGGER
from smks_core.src.maya.selection.pymel import select_items, get_selected_items
from smks_core.src.maya.nodes.shapes.get.pymel import get_items_ghost_shapes

from supa.lib.py_tools.qt.dialogs.maya_dialog import MayaDialog
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon
from supa.lib.py_tools.qt.widgets.curve_script_ui import CurveScriptUi


class ShapeToolsDialog(MayaDialog):
    ui_name = 'Shape_Tools_Dialog'
    icon_name = 'shapes'

    def __init__(self):
        super().__init__()
        self._controller = None

        layout = QtWidgets.QVBoxLayout()

        self.curve_script_ui = CurveScriptUi()

        select_ghost_shapes_button = SmartButton(
            callback=self._select_ghost_shapes, icon=SmartIcon('ghost'))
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
        return get_selected_items()

    def _select_ghost_shapes(self):
        if not self.selected_items:
            raise RuntimeError('Please select items')
        ghost_shapes = get_items_ghost_shapes(self.selected_items)
        LOGGER.info('Found {} ghost shapes.'.format(len(ghost_shapes)))
        if ghost_shapes:
            LOGGER.info(
                'Selecting the {} found ghost shapes.'
                .format(len(ghost_shapes)))
            select_items(ghost_shapes)
