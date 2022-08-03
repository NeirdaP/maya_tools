from qtpy import QtWidgets
from smks_core.logging import LOGGER
from smks_core.utils.python.properties import ctrl_property


class ParentAndOrientLayout(QtWidgets.QHBoxLayout):

    auto_parent = ctrl_property('auto_parent')
    auto_orient = ctrl_property('auto_orient')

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

    def set_controller(self, controller):
        self._controller = controller

        self.auto_parent_cb.setChecked(self.auto_parent)
        self.auto_orient_cb.setChecked(self.auto_orient)

        self.auto_parent_cb.stateChanged.connect(self.set_auto_parent)
        self.auto_orient_cb.stateChanged.connect(self.set_auto_orient)
