from qtpy import QtWidgets
from smks_core.utils.python.properties import ctrl_property


class LocalAxesLayout(QtWidgets.QHBoxLayout):

    show_local_axes = ctrl_property('show_local_axes')

    def __init__(self, *args, **kwargs):
        super(LocalAxesLayout, self).__init__(*args, **kwargs)
        self._controller = None

        self.show_local_axes_cb = QtWidgets.QCheckBox()
        tooltip = 'Activate the Local Rotation Axes display for newly ' \
                  'created items.'
        self.show_local_axes_cb.setToolTip(tooltip)
        self.addWidget(self.show_local_axes_cb)
        label = QtWidgets.QLabel('Show Local Axes')
        label.setToolTip(tooltip)
        self.addWidget(label)

        self.addStretch()

    @property
    def controller(self):
        return self._controller

    def set_show_local_axes(self, state):
        self.controller.show_local_axes = state
        self.controller.print_model()

    def set_controller(self, controller):
        self._controller = controller
        self.show_local_axes_cb.setChecked(self.show_local_axes)
        self.show_local_axes_cb.stateChanged.connect(self.set_show_local_axes)
