from qtpy import QtWidgets
from .shape_scale_layout import ShapeScaleLayout
from supa.lib.py_tools.qt.combo_boxes import MirrorPlaneComboBox
from smks_core.utils.python.properties import ctrl_property


class ScaleAndMirrorPlaneLayout(QtWidgets.QHBoxLayout):
    mirror_plane_index = ctrl_property('mirror_plane_index', 0)

    def __init__(self, *args, **kwargs):
        super(ScaleAndMirrorPlaneLayout, self).__init__(*args, **kwargs)
        self._controller = None

        self.shape_scale_layout = ShapeScaleLayout()
        self.addLayout(self.shape_scale_layout)

        tooltip = 'Auto Mirror accross plane'
        self.mirror_plane_combo_box = MirrorPlaneComboBox()
        self.mirror_plane_combo_box.setToolTip(tooltip)
        self.addWidget(self.mirror_plane_combo_box)
        self.addWidget(QtWidgets.QLabel('Auto Mirror Plane'))

    @property
    def controller(self):
        return self._controller

    def _set_mirror_plane_index(self, index):
        self.mirror_plane_index = index

    def set_controller(self, controller):
        self._controller = controller

        self.shape_scale_layout.set_controller(controller)
        self.mirror_plane_combo_box.setCurrentIndex(self.mirror_plane_index)
        self.mirror_plane_combo_box.currentIndexChanged.connect(
            self._set_mirror_plane_index)
