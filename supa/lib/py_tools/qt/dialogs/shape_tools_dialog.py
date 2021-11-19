from smks_core.utils.python import logging_tools
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.utils.maya import selection
from smks_core.utils.maya import shapes
from supa.lib.py_tools.qt.widgets import curve_script_ui


class ShapeToolsDialog(MayaDockableDialog):
    ui_name = 'Shape_Tools_Dialog'

    def __init__(self, controller, *args, **kwargs):
        super(ShapeToolsDialog, self).__init__(*args, **kwargs)
        self.controller = controller
        self.model = self.controller.model

        layout = QtWidgets.QVBoxLayout()

        # Curve Script --------------------------------------------------------
        self.model.curve_script_ui = curve_script_ui.CurveScriptUi(
            model=self.model)
        # ---------------------------------------------------------------------

        # Select Ghost Shapes Button ------------------------------------------
        select_ghost_shapes_button = sw.SmartButton(
            callback=self._select_ghost_shapes, icon=sw.SmartIcon('ghost'))
        # ----------------------------------------------------------------------
        layout.addWidget(self.model.curve_script_ui)
        layout.addWidget(select_ghost_shapes_button)
        layout.addStretch(1)

        self.setLayout(layout)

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
