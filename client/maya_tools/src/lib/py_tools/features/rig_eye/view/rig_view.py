from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from .mod_view.eye_mod_dialog import EyeMayaWidget, EyeModWidget


class EyeRigDialog(EyeMayaWidget):
    ui_name = 'Eye Rig Dialog'
    icon_name = 'eye_dialog'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.setLayout(QtWidgets.QVBoxLayout())
        # self.widget = EyeRigWidget()
        # self.layout().addWidget(self.widget)


class EyeRigWidget(EyeModWidget):
    """Eye Rig Widget"""

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rig_eye_button = SmartButton(icon=SmartIcon('rig'))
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
        super().set_controller(controller)
        self.rig_eye_button.subscribe(controller.create_rig)
