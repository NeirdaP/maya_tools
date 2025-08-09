from qtpy.QtWidgets import QVBoxLayout

from maya_tools.supa.lib.py_tools.base_mvc_pattern.view import BaseMVCMayaWidget
from maya_tools.supa.lib.py_tools.features.rig_eye.view.mod_view.eye_mod_widget import \
    EyeModWidget


class EyeMayaWidget(BaseMVCMayaWidget):
    ui_name = 'Eye Mod Dialog'
    icon_name = 'eye_dialog'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setLayout(QVBoxLayout())
        self.widget = EyeModWidget()
        self.layout().addWidget(self.widget)

    def set_current_eye_loc(self, *args, **kwargs):
        self.widget.set_current_eye_loc(*args, **kwargs)
