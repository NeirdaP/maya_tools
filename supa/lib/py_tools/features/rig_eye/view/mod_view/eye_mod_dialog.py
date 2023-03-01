from qtpy import QtWidgets
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCDialog
from .eye_mod_widget import EyeModWidget


class EyeModDialog(AbstractMVCDialog):
    ui_name = 'Eye Mod Dialog'
    icon_name = 'eye_dialog'

    def __init__(self, *args, **kwargs):
        super(EyeModDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = EyeModWidget()
        self.layout().addWidget(self.widget)

    def set_current_eye_loc(self, *args, **kwargs):
        self.widget.set_current_eye_loc(*args, **kwargs)
