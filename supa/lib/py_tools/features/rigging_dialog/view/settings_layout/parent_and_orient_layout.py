from qtpy import QtWidgets
from smks_core.logging import LOGGER
from smks_core.utils.python.properties import ctrl_property
from supa.lib.py_tools.qt import combo_boxes


class ParentAndOrientLayout(QtWidgets.QHBoxLayout):

    auto_parent = ctrl_property('auto_parent')
    auto_orient = ctrl_property('auto_orient')
    mirror_plane_index = ctrl_property('mirror_plane_index', 0)
    mirror_plane = ctrl_property('mirror_plane', None)

    def __init__(self, *args, **kwargs):
        super(ParentAndOrientLayout, self).__init__(*args, **kwargs)
        self._controller = None

        check_boxes = []
        for feature in ('Parent', 'Orient'):
            label = 'Auto {}'.format(feature)
            tooltip = '{} newly created items.'.format(label)
            check_box = QtWidgets.QCheckBox()
            check_box.setToolTip(tooltip)
            self.addWidget(check_box)
            label = QtWidgets.QLabel(label)
            label.setToolTip(tooltip)
            self.addWidget(label)
            check_boxes.append(check_box)
        self.auto_parent_cb = check_boxes[0]
        self.auto_orient_cb = check_boxes[1]

        tooltip = 'Auto Mirror accross plane'
        self.mirror_plane_combo_box = combo_boxes.MirrorPlaneComboBox()
        self.mirror_plane_combo_box.setToolTip(tooltip)
        self.addWidget(self.mirror_plane_combo_box)
        self.addWidget(QtWidgets.QLabel('Auto Mirror Plane'))

        self.addStretch()

    @property
    def controller(self):
        return self._controller

    def set_auto_parent(self, state):
        self.controller.auto_parent = state
        LOGGER.info('self.auto_parent: {}'.format(self.auto_parent))
        self.controller.print_model()

    def set_auto_orient(self, state):
        self.controller.auto_orient = state
        LOGGER.info('self.auto_orient: {}'.format(self.auto_orient))

        self.controller.print_model()

    def set_mirror_plane_index(self, index):
        self.mirror_plane_index = index

    def set_controller(self, controller):
        self._controller = controller

        self.auto_parent_cb.setChecked(self.auto_parent)
        self.auto_orient_cb.setChecked(self.auto_orient)

        self.auto_parent_cb.stateChanged.connect(self.set_auto_parent)
        self.auto_orient_cb.stateChanged.connect(self.set_auto_orient)
        self.mirror_plane_combo_box.setCurrentIndex(self.mirror_plane_index)
        self.mirror_plane_combo_box.currentIndexChanged.connect(
            self.set_mirror_plane_index)
