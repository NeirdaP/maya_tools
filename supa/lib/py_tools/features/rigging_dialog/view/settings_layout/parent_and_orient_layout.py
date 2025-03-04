from qtpy.QtCore import Signal
from qtpy.QtWidgets import QHBoxLayout, QCheckBox, QLabel


class ParentAndOrientLayout(QHBoxLayout):
    show_local_axes_changed = Signal(bool)
    auto_parent_changed = Signal(bool)
    auto_orient_changed = Signal(bool)
    auto_rig_changed = Signal(bool)
    auto_color_changed = Signal(bool)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None

        check_boxes = []
        for feature in ('Show Local Axes', 'Parent', 'Orient', 'Rig', 'Color'):
            label = f'Auto {feature}'
            tooltip = f'{label} newly created items.'
            check_box = QCheckBox()
            check_box.setToolTip(tooltip)
            self.addWidget(check_box)
            label = QLabel(label)
            label.setToolTip(tooltip)
            self.addWidget(label)
            check_boxes.append(check_box)
        self.show_local_axes_cb = check_boxes[0]
        self.show_local_axes_cb.stateChanged.connect(
                self.show_local_axes_changed.emit)

        self.auto_parent_cb = check_boxes[1]
        self.auto_parent_cb.stateChanged.connect(
                self.auto_parent_changed.emit)

        self.auto_orient_cb = check_boxes[2]
        self.auto_orient_cb.stateChanged.connect(
                self.auto_orient_changed.emit)

        self.auto_rig_cb = check_boxes[3]
        self.auto_rig_cb.stateChanged.connect(
                self.auto_rig_changed.emit)

        self.auto_color_cb = check_boxes[4]
        self.auto_color_cb.stateChanged.connect(
                self.auto_color_changed.emit)


        self.addStretch()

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
