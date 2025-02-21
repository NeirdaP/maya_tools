from qtpy import QtWidgets
from smks_core.src.python.properties import model_property

"""
from .local_axes_layout import LocalAxesLayout
self.local_axes_layout = LocalAxesLayout()
self.addLayout(self.local_axes_layout)
"""


class ParentAndOrientLayout(QtWidgets.QHBoxLayout):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None

        check_boxes = []
        for feature in ('Show Local Axes', 'Parent', 'Orient', 'Rig', 'Color'):
            label = 'Auto {}'.format(feature)
            tooltip = '{} newly created items.'.format(label)
            check_box = QtWidgets.QCheckBox()
            check_box.setToolTip(tooltip)
            self.addWidget(check_box)
            label = QtWidgets.QLabel(label)
            label.setToolTip(tooltip)
            self.addWidget(label)
            check_boxes.append(check_box)
        self.show_local_axes_cb = check_boxes[0]
        self.auto_parent_cb = check_boxes[1]
        self.auto_orient_cb = check_boxes[2]
        self.auto_rig_cb = check_boxes[3]
        self.auto_color_cb = check_boxes[4]

        self.addStretch()

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    show_local_axes = model_property('show_local_axes', True)
    auto_parent = model_property('auto_parent', True)
    auto_orient = model_property('auto_orient', True)
    auto_rig = model_property('auto_rig', True)
    auto_color = model_property('auto_color', True)

    def _set_show_local_axes(self, state):
        self.show_local_axes = bool(state)

    def _set_auto_parent(self, state):
        self.auto_parent = state

    def _set_auto_orient(self, state):
        self.auto_orient = state

    def _set_auto_rig(self, state):
        self.auto_rig = state

    def _set_auto_color(self, state):
        self.auto_color = state

    def set_controller(self, controller):
        self._controller = controller

        settings = (
            (self.auto_parent_cb, self.auto_parent, self._set_auto_parent),
            (self.auto_orient_cb, self.auto_orient, self._set_auto_orient),
            (self.show_local_axes_cb, self.show_local_axes,
             self._set_show_local_axes),
            (self.auto_rig_cb, self.auto_rig, self._set_auto_rig),
            (self.auto_color_cb, self.auto_color, self._set_auto_color),
        )
        for check_box, value, callback in settings:
            check_box.setChecked(value)
            check_box.stateChanged.connect(callback)
