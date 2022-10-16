from smks_core.logging import LOGGER
from qtpy import QtGui, QtWidgets, QtCore
from smks_core.utils.maya.animation import set_default_tangent
from smks_core.utils.maya.animation import IN_TAN_TYPES
from smks_core.utils.maya.animation import OUT_TAN_TYPES
from supa.lib.py_tools.qt import smart_widgets as sw


class TangentUi(QtWidgets.QGroupBox):

    def __init__(self, model, parent=None):
        super(TangentUi, self).__init__(parent)

        self.model = model

        self.setTitle('Default Tangent Type')

        layout = QtWidgets.QVBoxLayout()

        grid_layout = QtWidgets.QGridLayout()

        settings = (
            (self.set_default_in_trangents, IN_TAN_TYPES),
            (self.set_default_out_trangents, OUT_TAN_TYPES),
        )
        i = 0
        combo_boxes = []
        for callback, modes in settings:
            name_parts = callback.__name__.split('_')
            q_label = QtWidgets.QLabel(name_parts[2].capitalize())
            q_label.setAlignment(QtCore.Qt.AlignCenter)
            combo_box = QtWidgets.QComboBox()
            for mode in modes:
                # icon_path = ressources_manager.get_icon_path(
                #     '{}Tangent'.format(mode))
                # pixmap = QtGui.QPixmap(icon_path)
                # icon = QtGui.QIcon(pixmap)
                icon = sw.SmartIcon('{}Tangent'.format(mode))
                combo_box.addItem(icon, mode.capitalize())
            combo_box.activated.connect(callback)
            grid_layout.addWidget(q_label, 0, i)
            grid_layout.addWidget(combo_box, 1, i)
            i += 1
            combo_boxes.append(combo_box)
        self.in_combo_box, self.out_combo_box = combo_boxes

        layout.addLayout(grid_layout)

        self.setLayout(layout)

    @staticmethod
    def tangent_combo_box_activated(index):
        logger = LOGGER.getLogger('maya_tools.py_tools')

        logger.debug('index: {}'.format(index))

    def set_default_in_trangents(self):
        tangent_type = IN_TAN_TYPES[
            self.in_combo_box.currentIndex()]
        set_default_tangent(tangent_mode='in', tangent_type=tangent_type)

    def set_default_out_trangents(self):
        tangent_type = OUT_TAN_TYPES[
            self.out_combo_box.currentIndex()]
        set_default_tangent(tangent_mode='out', tangent_type=tangent_type)
