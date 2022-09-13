from qtpy import QtWidgets
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCDialog
from .mod_view import EyeModWidget


class EyeRigDialog(AbstractMVCDialog):
    ui_name = 'Eye Rig Dialog'
    icon_name = 'eye_dialog'

    def __init__(self, *args, **kwargs):
        super(EyeRigDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = EyeRigWidget()
        self.layout().addWidget(self.widget)


class EyeRigWidget(EyeModWidget):
    """Eye Rig Widget"""

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super(EyeRigWidget, self).__init__(*args, **kwargs)
        self.rig_eye_button = sw.SmartButton(icon=sw.SmartIcon('rig'))
        self.main_layout.addWidget(self.rig_eye_button)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    # @decorators.notify_user
    # def _rig_eye_meshes(self):
    #     """
    #     Rig en existing eye msh system grp driven by a placement/scale locator.
    #     """
    #     self.controller.create_rig()

    def set_controller(self, controller):
        super(EyeRigWidget, self).set_controller(controller)
        self.rig_eye_button.subscribe(self.controller.create_rig)

