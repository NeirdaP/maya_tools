from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QHBoxLayout, QCheckBox, QLabel


class ParentAndOrientWidget(QWidget):
    auto_show_local_axes_changed = Signal(bool)
    auto_parent_changed = Signal(bool)
    auto_orient_changed = Signal(bool)
    auto_rig_changed = Signal(bool)
    auto_color_changed = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        check_boxes = []
        for feature in ('Show Local Axes', 'Parent', 'Orient', 'Rig', 'Color'):
            label = f'Auto {feature}'
            tooltip = f'{label} newly created items.'
            check_box = QCheckBox(parent=self)
            check_box.setToolTip(tooltip)
            main_layout.addWidget(check_box)
            label = QLabel(label, parent=self)
            label.setToolTip(tooltip)
            main_layout.addWidget(label)
            check_boxes.append(check_box)

        self._auto_show_local_axes_cb = check_boxes[0]
        self._auto_show_local_axes_cb.stateChanged.connect(
                self.auto_show_local_axes_changed.emit)

        self._auto_parent_cb = check_boxes[1]
        self._auto_parent_cb.stateChanged.connect(
                self.auto_parent_changed.emit)

        self._auto_orient_cb = check_boxes[2]
        self._auto_orient_cb.stateChanged.connect(
                self.auto_orient_changed.emit)

        self._auto_rig_cb = check_boxes[3]
        self._auto_rig_cb.stateChanged.connect(self.auto_rig_changed.emit)

        self._auto_color_cb = check_boxes[4]
        self._auto_color_cb.stateChanged.connect(self.auto_color_changed.emit)

        main_layout.addStretch()

        self.setLayout(main_layout)

    def set_auto_show_local_axes(self, state):
        self._auto_show_local_axes_cb.setChecked(state)

    def set_auto_parent(self, state):
        self._auto_parent_cb.setChecked(state)

    def set_auto_orient(self, state):
        self._auto_orient_cb.setChecked(state)

    def set_auto_rig(self, state):
        self._auto_rig_cb.setChecked(state)

    def set_auto_color(self, state):
        self._auto_color_cb.setChecked(state)

    def set_controller(self):
        raise DeprecationWarning('Please delete this method')
        settings = (
            (self._auto_parent_cb, self.auto_parent, self._set_auto_parent),
            (self._auto_orient_cb, self.auto_orient, self._set_auto_orient),
            (self._auto_show_local_axes_cb, self.auto_show_local_axes,
             self._set_show_local_axes),
            (self._auto_rig_cb, self.auto_rig, self._set_auto_rig),
            (self._auto_color_cb, self.auto_color, self._set_auto_color),
        )
        for check_box, value, callback in settings:
            check_box.setChecked(value)
            check_box.stateChanged.connect(callback)
