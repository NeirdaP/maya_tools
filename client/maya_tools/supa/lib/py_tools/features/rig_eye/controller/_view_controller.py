from smks_core.src.logging.singletons import LOGGER

from maya_tools.supa.lib.py_tools.features.rig_eye.view.mod_view.eye_mod_dialog import \
    EyeMayaWidget
from maya_tools.supa.lib.py_tools.features.rig_eye.view.rig_view import EyeRigDialog
from maya_tools.supa.lib.py_tools.features.rig_eye.view.dev_view import EyeDevDialog


class ViewController(object):
    def __init__(self):
        super(ViewController, self).__init__()
        # self.view = None

    #         ___          __   __   __   __   ___  __  ___    ___  __
    # \  / | |__  |  |    |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    #  \/  | |___ |/\|    |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def create_cornea(self):
        return self.view.create_cornea

    @property
    def create_eyeball(self):
        return self.view.create_eyeball

    @property
    def create_iris(self):
        return self.view.create_iris

    @property
    def create_pupil(self):
        return self.view.create_pupil

    @property
    def selected_center_item(self):
        LOGGER.debug('Returning selected_center_item: {}'.format(
            self.view.center))
        if self.view.center == '':
            return None
        else:
            return self.view.center

    @property
    def selected_tip_item(self):
        LOGGER.debug('Returning selected_tip_item: {}'.format(
            self.view.tip))
        if self.view.tip == '':
            return None
        else:
            return self.view.tip

    @property
    def selected_side(self):
        LOGGER.debug('Returning selected_tip_item: {}'.format(
            self.view.side))
        if self.view.side == '':
            return None
        else:
            return self.view.side

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_view(self, view_type):
        VIEWS = {
            'mod': EyeMayaWidget,
            'rig': EyeRigDialog,
            'dev': EyeDevDialog
        }
        self.view = VIEWS.get(view_type)(self)
        self.view.show()

    def create_mod_view(self):
        self.create_view('mod')

    def create_rig_view(self):
        self.create_view('rig')

    def create_dev_view(self):
        self.create_view('dev')

    def _set_current_eye_loc(self, eye_loc):
        self.view.set_current_eye_loc(eye_loc)
        # self.view.update_model_label()

    def _update_view_model(self):
        LOGGER.info('Checking view type...')
        LOGGER.info('self.view: {}'.format(type(self.view)))
        if isinstance(self.view, EyeDevDialog):
            LOGGER.info('View is EyeDevDialog! Updating models label...')
            self.view.update_eye_loc_model()
