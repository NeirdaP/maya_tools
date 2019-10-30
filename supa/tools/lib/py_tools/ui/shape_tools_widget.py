import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection, shapes
from supa.tools.lib.py_tools.ui.blocs import curve_script_ui
from supa.tools.lib.ressources import ressources_manager


# reload(selection)
# reload(shapes)
# reload(curve_script_ui)
# reload(ressources_manager)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

ghost_icon_path = ressources_manager.get_icon_path('ghost_icon')
LOGGER.debug('ghost_icon_path: {}'.format(ghost_icon_path))


class ShapeToolsWidget(QtWidgets.QWidget):
    def __init__(self, model, parent=None):
        super(ShapeToolsWidget, self).__init__(parent=parent)
        self.model = model

        logger = logging.getLogger('ShapeToolsWidget')
        logger.setLevel(logging.INFO)

        layout = QtWidgets.QVBoxLayout()

        # Curve Script --------------------------------------------------------
        self.model.curve_script_ui = curve_script_ui.CurveScriptUi(
            model=self.model)
        # ---------------------------------------------------------------------

        # Select Ghost Shapes Button ------------------------------------------
        select_ghost_shapes_button = QtWidgets.QPushButton(
            "Select Ghost Shapes")
        ghost_pixmap = QtGui.QPixmap(ghost_icon_path)
        ghost_icon = QtGui.QIcon(ghost_pixmap)
        select_ghost_shapes_button.setIcon(ghost_icon)
        select_ghost_shapes_button.clicked.connect(
            self._select_ghost_shapes_button_clicked)
        # ----------------------------------------------------------------------
        layout.addWidget(self.model.curve_script_ui)
        layout.addWidget(select_ghost_shapes_button)
        layout.addStretch(1)

        self.setLayout(layout)

    def _select_ghost_shapes_button_clicked(self):
        logger = logging.getLogger('_select_ghost_shapes_button_clicked')
        logger.setLevel(logging.DEBUG)

        selected_items = selection.get_selected_items()
        ghost_shapes = shapes.get_items_ghost_shapes(selected_items)
        logger.info('Found {} ghost shapes.'.format(len(ghost_shapes)))
        if ghost_shapes:
            logger.info(
                'Selecting the {} found ghost shapes.'
                .format(len(ghost_shapes)))
            selection.select_items(ghost_shapes)
