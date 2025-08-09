from smks_core.src.logging.singletons import LOGGER
from smks_core.pipe.path_tools import get_current_project_from_scene_name
from smks_core.src.python import get_current_user
from maya_tools.supa.lib.py_tools.supa_anim_bank import path
from maya_tools.supa.lib.py_tools.supa_anim_bank import model
from maya_tools.supa.lib.py_tools.supa_anim_bank import data_manager


class Controller(object):

    def __init__(self, ui=None):
        super(Controller, self).__init__()
        self.model = model.SkinViewModel()
        self.ui = ui
        self._initialize()

    def _initialize(self):

        self.model.default_icon_path = path.get_default_icon_path()
        LOGGER.debug(
            'default_icon_path: {}'.format(self.model.default_icon_path))

        self.model.locked_texture_path = path.get_locked_texture_path()
        LOGGER.debug(
            'locked_texture_path: {}'.format(self.model.locked_texture_path))

        # from scene name
        self.model.current_project = get_current_project_from_scene_name()
        LOGGER.debug(
            'current_project: {}'.format(self.model.current_project))

        real_user = get_current_user()
        override_user = self.model.current_user_override
        if override_user:
            self.set_current_user(override_user)
        else:
            self.set_current_user(real_user)
        LOGGER.debug(
            'current_user: {}'.format(self.model.current_user))

        self.model.registered_assets = data_manager.get_registered_assets(
            self.model.current_project)
        LOGGER.debug(
            'registered_assets: {}'.format(self.model.registered_assets))

    # Get Methods
    def get_current_project(self):
        LOGGER.debug(
            'Current project: {}'.format(self.model.current_project))
        return self.model.current_project

    def get_selected_project(self):
        LOGGER.debug(
            'Selected project: {}'.format(self.model.selected_project))
        return self.model.selected_project

    def get_current_user(self):
        LOGGER.debug('Current user: {}'.format(self.model.current_user))
        return self.model.current_user

    def get_selected_user(self):
        LOGGER.debug('Selected user: {}'.format(self.model.selected_user))
        return self.model.selected_user

    def edit_anim_data(self):
        self.ui.edit_anim_data()

    # Set methods
    def set_current_user(self, user_name):
        self.model.current_user = user_name

    def set_selected_project(self, project):
        LOGGER.debug('project: {}'.format(project))

        # Update models's 'selected_project' value
        LOGGER.debug('Setting selected project in models...')
        self.model.selected_project = project
        LOGGER.debug(
            'self.model.selected_project: {}'
            .format(self.model.selected_project))

        LOGGER.debug('Getting registered_users...')
        self.model.registered_users = data_manager.get_registered_users(
            self.model.selected_project)
        LOGGER.debug(
            'self.model.registered_users: {}'
            .format(self.model.registered_users))

        LOGGER.debug('Getting registered_assets...')
        self.model.registered_assets = data_manager.get_registered_assets(
            self.model.selected_project)
        LOGGER.debug(
            'self.model.registered_assets: {}'
            .format(self.model.registered_assets))

    def set_selected_time_mode(self, time_mode):
        LOGGER.debug('time_mode: {}'.format(time_mode))

        self.model.selected_time_mode = time_mode

        LOGGER.debug("Looking for time_mode '{}' index...".format(time_mode))
        index = self.ui.time_mode_combo_box.findText(time_mode)
        LOGGER.debug('index: {}'.format(index))
        if index:
            self.ui.time_mode_combo_box.setCurrentIndex(index)
