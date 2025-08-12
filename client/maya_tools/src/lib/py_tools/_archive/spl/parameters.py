import os
import getpass
from maya_tools.src.lib.py_tools.spl import spl_mayaUtilities

import supa.lib.py_tools.debug_lib as dg
# reload(dg)


class Parameters(object):
    def __init__(self):
        super(Parameters, self).__init__()
        self.debug = 0
        self.mut = spl_mayaUtilities.SplMayaUt()

    def get_project_from_scene(self, query):
        '''
        example: P:\KABARET_PROJECTS
        '''
        current_maya_scene = self.mut.get_scene_name()
        scene_parts = current_maya_scene.split('/')
        LOGGER.info(2, self.debug, 'scene_parts: {}'.format(scene_parts))
        expected_root_name = 'KABARET_PROJECTS'
        if scene_parts[1] != expected_root_name:
            raise NameError(
                "scene_parts[1] {} is different from expected_root_name {}"
                .format(scene_parts[1], expected_root_name))
        project = scene_parts[2]

        root_project_path = os.path.join(
            scene_parts[0], os.path.sep, scene_parts[1])
        if query == 'root':
            return root_project_path
        elif query == 'project':
            return project
        else:
            raise NameError("Unrecognized query '{}'".format(query))

    def get_root_project_path(self):
        root_project_path = self.get_project_from_scene('root')
        return root_project_path

    def get_project(self):
        '''
        example: IAM
        '''
        project = self.get_project_from_scene('project')
        if not project:
            raise RuntimeError("Unknown project '{}'".format(project))
        return project

    # def get_project_path(self):
    #     '''
    #     example: P:\KABARET_PROJECTS\IAM
    #     '''
    #     project_path = os.path.join(
    #         self.get_root_project_path(), self.get_project())
    #     return project_path

    def get_user(self):
        return getpass.getuser()

    # ------------------------------------------------------------------------
    def get_data_path(self):
        '''
        example: L:\SCRIPTBANK\Maya\SetupLIB\_spl_data
        '''
        data_path = os.path.join(
            'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', '_spl_data')
        return data_path

    def get_config_data_path(self):
        '''
        example: L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\_config
        '''
        data_path = self.get_data_path()
        config_data_path = os.path.join(data_path, '_config')
        return config_data_path

    def get_config_prefs_path(self):
        '''
        example:
        L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\_config\prefs
        '''
        config_data_path = self.get_config_data_path()
        config_prefs_path = os.path.join(
            config_data_path, 'prefs')
        return config_prefs_path

    def get_users_prefs_file_path(self):
        '''
        example:
        L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\_config\prefs\spl_usersPrefs.json
        '''
        config_prefs_path = self.get_config_prefs_path()
        users_prefs_file_name = 'spl_usersPrefs.json'
        users_prefs_file_path = os.path.join(
            config_prefs_path, users_prefs_file_name)
        return users_prefs_file_path

    def get_config_icons_path(self):
        '''
        example:
        L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\_config\icons
        '''
        config_data_path = self.get_config_data_path()
        config_icons_path = os.path.join(
            config_data_path, 'icons')
        return config_icons_path

    def get_default_icon_file_path(self):
        config_data_path = self.get_config_icons_path()
        default_icon_file_name = 'spl_defaultPosePic.png'
        default_icon_file_path = os.path.join(
            config_data_path, default_icon_file_name)
        return default_icon_file_path

    def get_anim_icon_file_path(self):
        '''
        example:
        L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\_config\icons\spl_anim_mode_icon.png
        '''
        config_icons_path = self.get_config_icons_path()
        # anim_icon_file_name = 'spl_animIcon.png'
        anim_icon_file_name = 'spl_anim_mode_icon.png'
        anim_icon_file_path = os.path.join(
            config_icons_path, anim_icon_file_name)
        return anim_icon_file_path

    def get_reload_icon_file_path(self):
        '''
        example:
        L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\_config\icons\spl_reload_button_icon.png
        '''
        config_icons_path = self.get_config_icons_path()
        # reload_button_icon_name = 'animUI_mu_reload_pic.png'
        reload_button_icon_name = 'spl_reload_button_icon.png'
        reload_icon_file_path = os.path.join(
            config_icons_path, reload_button_icon_name)
        return reload_icon_file_path

    def get_posing_icon_file_path(self):
        '''
        example:
        L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\_config\icons\spl_posing_mode_icon.png
        '''
        config_icons_path = self.get_config_icons_path()
        # posing_button_icon_name = ''spl_controllerIcon.png''
        posing_button_icon_name = 'spl_posing_mode_icon.png'
        controller_icon_file_path = os.path.join(
            config_icons_path, posing_button_icon_name)
        return controller_icon_file_path

    def get_projects_data_path(self):
        '''
        example: L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\projects
        '''
        data_path = self.get_data_path()
        projects_data_path = os.path.join(data_path, 'projects')
        return projects_data_path

    def get_project_data_path(self, project):
        '''
        example: L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\projects\IAM
        '''
        if not project:
            raise RuntimeError("Given project is: '{}'.".format(project))

        data_path = self.get_projects_data_path()
        project_data_path = os.path.join(data_path, project)
        return project_data_path

    def get_project_data_file_path(self, project):
        '''
        example:
        L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\projects\IAM\project_data.json
        '''
        if not project:
            raise RuntimeError("Given project is: '{}'.".format(project))

        project_data_path = self.get_project_data_path(project)
        project_data_file_name = 'project_data.json'
        project_data_file_path = os.path.join(
            project_data_path, project_data_file_name)
        return project_data_file_path

    def get_mode_data_path(self, project, mode):
        '''
        Returns the path location to saved files for given project and mode
        example: L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\projects\IAM\Anims
        example: L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\projects\IAM\Posings
        '''
        if not project:
            raise RuntimeError("Given project is: '{}'.".format(project))
        if not mode:
            raise RuntimeError("Given mode is: '{}'.".format(mode))

        allowed_modes = ['Posing', 'Anim', 'Mia']
        if mode not in allowed_modes:
            raise RuntimeError(
                "mode '{}' is not an allowed. Allowed modes are: '{}'."
                .format(mode, allowed_modes))
        project_data_path = self.get_project_data_path(project)
        mode_data_path = os.path.join(project_data_path, mode)
        return mode_data_path

    def get_character_default_icon_path(self):
        character_default_icon_path = os.path.join(
            self.ui_preset_path, 'spl_charDefaultIcon.png')
        return character_default_icon_path

    def get_character_icon_path(self, character):
        if not character:
            raise RuntimeError("Given character is: '{}'.".format(character))

        char_path = self.char_path
        char_icon_name = '{}_default_pic.jpg'.format(self.char_path)
        char_basic_icon_path = os.path.join(char_path, char_icon_name)

        LOGGER.info(
            2, self.debug, 'char_basic_icon_path: {}'
            .format(char_basic_icon_path))

        return char_basic_icon_path

    def get_save_path(self, project, mode, user, character, user_input):
        '''
        examples:
        L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\projects\IAM\Anims
        L:\SCRIPTBANK\Maya\SetupLIB\_spl_data\projects\IAM\Posings
        '''
        mode_data_path = self.get_mode_data_path(project, mode)
        file_core_name = '_'.join([mode, user, character, user_input])
        save_path = os.path.join(mode_data_path, file_core_name)
        return save_path

    def get_json_save_path(self, project, mode, user, character, user_input):
        '''
        examples:
        '''
        save_path = self.get_save_path(
            project, mode, user, character, user_input)
        json_save_path = '{}.json'.format(save_path)
        return json_save_path

    def get_icon_save_path(self, project, mode, user, character, user_input):
        '''
        examples:
        '''
        save_path = self.get_save_path(
            project, mode, user, character, user_input)
        jpg_save_path = '{}.jpg'.format(save_path)
        return jpg_save_path

    # def name_file(self, asset='', modePose='', user='', namePose=''):
    #     return '_'.join(['spl', asset, modePose, user, namePose])

    def get_admin_users(self):
        admin_users = ['simonreynaud', 'dee']
        return admin_users

    def get_lead_users(self):
        lead_users = ['lan12', 'danny', 'tmonti']
        admin_users = self.get_admin_users()
        lead_users.extend(admin_users)
        return lead_users

    def get_allowed_users(self, user):
        allowed_users = ['ALL']
        allowed_registered_users = self.get_allowed_registered_users(user)
        allowed_users.extend(allowed_registered_users)
        return allowed_users

    def get_allowed_registered_users(self, user):
        allowed_registered_users = ['Public', '__BUGS__', user]
        return allowed_registered_users

    def name_not_a_project(self):
        return [
            '_KabaretStudioClusterAdmin_',
            'DemoProj', 'QLHist', 'DevProj', 'OrganDev']

    def balise_spl(self):
        return '[SPL]'

    # def get_assets_save_path(self):
    #     '''
    #     example: P:\KABARET_PROJECTS\IAM\SYSTEM\spl_data\characters
    #     '''
    #     data_save_path = self.get_data_path()
    #     characters_path = os.path.join(data_save_path, 'assets')
    #     return characters_path

    # def get_main_folder_path(self):
    #     main_folder_path = ''
    #     return main_folder_path

    # def get_ui_preset_path(self):
    #     ui_preset_path = os.path.join(
    #         self.get_main_folder_path(), 'spl_window', 'spl_files_lib')
    #     LOGGER.info(
    #         2, self.debug, 'ui_preset_path: {}'.format(ui_preset_path))
    #     return ui_preset_path

    # def get_user_pref_path(self):
    #     '''
    #     example: P:\KABARET_PROJECTS\IAM\SYSTEM\spl_data\users
    #     '''
    #     user_pref_path = os.path.join(
    #         self.get_data_path(), 'users')
    #     return user_pref_path

    # def get_user_pref_file(self):
    #     '''
    #     example: P:\KABARET_PROJECTS\IAM\SYSTEM\spl_data\users\simon
    #     '''
    #     user_prefs_path = os.path.join(
    #         self.get_user_pref_path(), 'spl_usersPrefs.json')
    #     return user_prefs_path

    # def path_mainFolder(self):
    #     this_path = self.this_filepath
    #     path = this_path.replace('\\spl_window\\spl_utilities_lib', '')
    #     return path

    # def path_forOtherUtilities(self):
    #     this_path = self.path_mainFolder()
    #     if getpass.getuser() == 'cgirard':
    #         this_path = os.path.join(
    #             self.den_of_cthulhu_path, 'SCRIPTS', 'python', 'SPL')

    #     return this_path

    # def path_utilities(self):
    #     path_mainFolder = self.path_mainFolder()
    #     path_utilities = path_mainFolder.replace(
    #         '%s' % (self.spl_name,), 'utilities_lib')
    #     return path_utilities

    # def get_base_path(self):
    #     path_mainFolder = self.path_forOtherUtilities()
    #     path_poseLib = path_mainFolder.replace(
    #         'SCRIPTS/python/SPL', 'PREF_files/SPL')
    #     return path_poseLib

    # def path_spl(self, char, modePose):
    #     return char + '/' + modePose
        # return self.path_mainFolder() + '/spl_usersPrefs.json'
