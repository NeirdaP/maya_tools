from smks_core.maya.axes import MIRROR_PLANES, AXES_VEC
from smks_core.python.properties import ctrl_property
from supa.lib.py_tools.qt.widgets.combo_boxes.abstract_axis_combo_box import (
    AbstractAxisComboBox)
from supa.lib.py_tools.qt.widgets.combo_boxes.constants import RGB_COLORS


class MirrorPlaneComboBox(AbstractAxisComboBox):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.axes = ['none'] + list(MIRROR_PLANES)
        self.axes_vec = [None] + list(AXES_VEC)
        self.colors = list(((0, 0, 0),) + RGB_COLORS)
        self.set_items()

    mirror_plane_index = ctrl_property('mirror_plane_index')
    mirror_plane = ctrl_property('mirror_plane')

    # def get(self):
    #     return self.get_axis_vec()

    def _set_mirror_plane_index(self, index):
        self.mirror_plane_index = index
        self.mirror_plane = self.get_axis_vec()

    def set_controller(self, controller):
        self._controller = controller
        self.currentIndexChanged.connect(self._set_mirror_plane_index)
