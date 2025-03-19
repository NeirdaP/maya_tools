from qtpy import QtWidgets

from supa.lib.py_tools.base_mvc_pattern.view import BaseMVCView
from supa.lib.py_tools.features.rig_eye.view.mod_view.eye_mod_widget import \
    EyeModWidget


class EyeModDialog(BaseMVCView):
    ui_name = 'Eye Mod Dialog'
    icon_name = 'eye_dialog'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = EyeModWidget()
        self.layout().addWidget(self.widget)

    def set_current_eye_loc(self, *args, **kwargs):
        self.widget.set_current_eye_loc(*args, **kwargs)
