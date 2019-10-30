import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.maya import lib, animation
from supa.tools.lib.ressources import ressources_manager

# reload(lib)
# reload(animation)
# reload(ressources_manager)


class TangentUi(QtWidgets.QGroupBox):

    def __init__(self, model, parent=None):
        super(TangentUi, self).__init__(parent)

        self.model = model

        self.setTitle('Default Tangent Type')

        layout = QtWidgets.QVBoxLayout()

        grid_layout = QtWidgets.QGridLayout()

        settings = (
            (self.set_default_in_trangents, lib.IN_TAN_TYPES),
            (self.set_default_out_trangents, lib.OUT_TAN_TYPES),
        )
        i = 0
        combo_boxes = []
        for callback, modes in settings:
            name_parts = callback.__name__.split('_')
            q_label = QtWidgets.QLabel(name_parts[2].capitalize())
            q_label.setAlignment(QtCore.Qt.AlignCenter)
            combo_box = QtWidgets.QComboBox()
            for mode in modes:
                icon_path = ressources_manager.get_icon_path('{}Tangent'.format(mode))
                pixmap = QtGui.QPixmap(icon_path)
                icon = QtGui.QIcon(pixmap)
                combo_box.addItem(icon, mode.capitalize())
            combo_box.activated.connect(callback)
            grid_layout.addWidget(q_label, 0, i)
            grid_layout.addWidget(combo_box, 1, i)
            i += 1
            combo_boxes.append(combo_box)
        self.in_combo_box, self.out_combo_box = combo_boxes

        layout.addLayout(grid_layout)

        self.setLayout(layout)

    def tangent_combo_box_activated(self, index):
        logger = logging.getLogger(':')
        logger.setLevel(logging.DEBUG)

        logger.debug('index: {}'.format(index))

    def set_default_in_trangents(self):
        tangent_type = lib.IN_TAN_TYPES[
            self.in_combo_box.currentIndex()]
        animation.set_default_tangent(
            tangent_mode='in', tangent_type=tangent_type)

    def set_default_out_trangents(self):
        tangent_type = lib.OUT_TAN_TYPES[
            self.out_combo_box.currentIndex()]
        animation.set_default_tangent(
            tangent_mode='out', tangent_type=tangent_type)
