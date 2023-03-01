from qtpy import QtWidgets
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCDialog
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCWidget
from smks_core.utils.python.properties import ctrl_property


class LocalAxeSettingsDialog(AbstractMVCDialog):
    ui_name = 'local_axes_settings_dialog'

    def __init__(self, *args, **kwargs):
        super(LocalAxeSettingsDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = LocalAxeSettingsWidget()
        self.layout().addWidget(self.widget)


class LocalAxeSettingsWidget(AbstractMVCWidget):

    show_local_axes = ctrl_property('show_local_axes')

    def __init__(self, *args, **kwargs):
        super(LocalAxeSettingsWidget, self).__init__(*args, **kwargs)

        self.setLayout(QtWidgets.QHBoxLayout())
        self.show_local_axes_cb = QtWidgets.QCheckBox()
        tooltip = 'Activate the Local Rotation Axes display for newly ' \
                  'created items.'
        self.show_local_axes_cb.setToolTip(tooltip)
        self.layout().addWidget(self.show_local_axes_cb)
        label = QtWidgets.QLabel('Show Local Axes')
        label.setToolTip(tooltip)
        self.layout().addWidget(label)

        self.layout().addStretch()

    def set_show_local_axes(self, state):
        self.controller.show_local_axes = state
        self.controller.print_model()

    def set_controller(self, controller):
        super(LocalAxeSettingsWidget, self).set_controller(controller)
        self.show_local_axes_cb.setChecked(self.show_local_axes)
        self.show_local_axes_cb.stateChanged.connect(self.set_show_local_axes)
