# Qtpy
from qtpy import QtWidgets

# Core - Maya
from smks_core.src.maya.core.enums import MayaSide

# Maya Tools
from maya_tools.src.lib.py_tools.base_mvc_pattern.view import (
    BaseMVCMayaWidget, BaseMVCWidget)
from maya_tools.src.lib.py_tools.features.pyker.limb_layouts import (
    DefaultLimbLayout)


class PykerDialog(BaseMVCMayaWidget):
    ui_name = 'Pyker Dialog'
    icon_name = 'pick'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = PykerWidget()
        self.layout().addWidget(self.widget)

    def fill(self):
        self.widget.fill()


class PykerWidget(BaseMVCWidget):
    def __init__(self, *args, **kwargs):
        super(PykerWidget, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.RIGHT = MayaSide.RIGHT
        self.CENTER = MayaSide.CENTER
        self.LEFT = MayaSide.LEFT

        right_group_box = QtWidgets.QGroupBox(self.RIGHT)
        center_group_box = QtWidgets.QGroupBox(self.CENTER)
        left_group_box = QtWidgets.QGroupBox(self.LEFT)

        self.right_grid_layout = QtWidgets.QGridLayout()
        self.center_grid_layout = QtWidgets.QGridLayout()
        self.left_grid_layout = QtWidgets.QGridLayout()

        right_group_box.setLayout(self.right_grid_layout)
        center_group_box.setLayout(self.center_grid_layout)
        left_group_box.setLayout(self.left_grid_layout)

        self.layout().addWidget(right_group_box, 0, 0)
        self.layout().addWidget(center_group_box, 0, 1)
        self.layout().addWidget(left_group_box, 0, 2)

        self.side_layouts = {
            self.RIGHT: self.right_grid_layout,
            self.CENTER: self.center_grid_layout,
            self.LEFT: self.left_grid_layout,
        }

    def fill(self):
        """
        Fill the view with widgets
        :return:
        :rtype:
        """

        # Temporary limb widget creation loop, to modify later
        settings = [
            ('arm', self.LEFT),
            ('arm', self.RIGHT),
            ('spine', self.CENTER),
            ('leg', self.LEFT),
            ('leg', self.RIGHT),
            ('root', self.CENTER),
        ]
        for i, (core_name, side) in enumerate(settings):
            # Temporary generic limb name, to modify later
            self.add_limb_widget(core_name, side)

    def add_limb_widget(self, limb_type, side):
        """
        add a limb_widget to self.layout()
        :return:
        :rtype:
        """
        limb_name = '{}_{}'.format(side, limb_type)
        side_layout = self.side_layouts.get(side)
        limb_group_box = QtWidgets.QGroupBox(limb_name)

        elements = ['element{}'.format(i) for i in range(5)]
        limb_group_box.setLayout(DefaultLimbLayout(elements, side))
        side_layout.addWidget(limb_group_box)
