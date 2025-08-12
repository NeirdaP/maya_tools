from maya_tools.src.lib.py_tools.spl import spl_windowUtilities
from maya_tools.src.lib.py_tools.spl import spl_generalUtilities
from maya_tools.src.lib.py_tools.spl import parameters
from maya_tools.src.lib.py_tools.spl import spl_widPose

import supa.lib.py_tools.debug_lib as dg

# reload(spl_windowUtilities)
# reload(spl_generalUtilities)
# reload(parameters)
# reload(spl_widPose)
# reload(dg)

# from spl_window.spl_utilities_lib.spl_windowUtilities \
# import spl_windowUt        as wut
# from spl_window.spl_utilities_lib.spl_generalUtilities \
# import spl_generalUt       as gut
# from spl_window.spl_utilities_lib.parameters \
# import parameters as var
# from spl_window.spl_window_lib.spl_mainDialog_lib.spl_widPose \
# import spl_widPose as widPose


class SplCommands(object):
    def __init__(self):
        super(SplCommands, self).__init__()
        self.debug = 0
        LOGGER.info(2, self.debug, 'SplCommands()...')

        self.wut = spl_windowUtilities.SplWindowUt()
        self.gut = spl_generalUtilities.SplGeneralUt()
        self.var = parameters.Parameters()

    def define_folderPathFromWid(self, main_widget):
        mode_button = main_widget.menuBar.mode_button
        projects_menu = main_widget.char_widget.projects_menu
        # On reccupere les donnees des widgets
        project = projects_menu.currentText()
        mode = mode_button.text()
        user = ''
        character = ''
        user_input = ''

        # On load les path de base
        # path_base = self.var.path_mainFolder()
        # path_mode = self.var.path_spl(project, modePose)

        project_id = projects_menu.currentIndex()
        if project_id == 0:
            # Retourne faux si l'un des menus n'est pas sette correctement
            return False
        else:
            final_save_path = self.var.get_save_path(
                project, mode, user, character, user_input)
            return final_save_path

    def reload_poses(self, main_widget):
        layout = main_widget.wid_scroll.saved_items_layout
        mode_button = main_widget.menuBar.mode_button
        # projects_menu = main_widget.char_widget.projects_menu
        project = main_widget.get_selected_project()
        if not project:
            print((
                "Could not get selected project: '{}'".format(project)))
            return

        mode = mode_button.text()

        # data_path = self.define_folderPathFromWid(main_widget)
        data_path = None
        project_data_file = None
        if project:
            project_data_file = self.var.get_project_data_file_path(project)
            if mode:
                data_path = self.var.get_mode_data_path(project, mode)
        if not data_path:
            raise RuntimeError(
                "given data_path is empty: '{}'".format(data_path))

        if not project_data_file:
            raise RuntimeError(
                "given project_data_file is empty: '{}'"
                .format(project_data_file))

        LOGGER.info(2, self.debug, "data_path: '{}'".format(data_path))
        LOGGER.info(
            2, self.debug, "project_data_file: '{}'".format(project_data_file))

        balise_spl = self.var.balise_spl()
        LOGGER.info(2, self.debug, "balise_spl: '{}'".format(balise_spl))

        if project_data_file:
            print("{} RELOAD PROJECT  from  '{}'...".format(
                balise_spl, project_data_file))
            if data_path:
                self.fill_poses(data_path, main_widget)
        else:
            self.wut.clear_layout(layout)
            print('{} You must choose a project'.format(balise_spl))

    def fill_poses(self, data_path, main_widget):
        debug = 1
        LOGGER.info(
            2, debug, 'fill_poses({}, {})...'.format(data_path, main_widget))
        users_menu = main_widget.char_widget.users_menu
        # print 'Loading {}s...'.format(users_menu.text())
        layout = main_widget.wid_scroll.saved_items_layout
        self.wut.clear_layout(layout)

        allFiles = self.gut.get_files_from_path(data_path, 'json')

        for i in range(len(allFiles)):
            parts = allFiles[i].split('\\')
            fName = parts[-1]
            name = fName.split('.')[0]
            w = 200
            pose_widget = spl_widPose.SplWidgetPose(
                main_widget, data_path, name, w, fName, users_menu)

            layout.addWidget(pose_widget)

    def isolate_pose(self, main_widget):
        wid_search = main_widget.wid_search.wid_lineSearch
        users_menu = main_widget.char_widget.users_menu
        assets_menu = main_widget.char_widget.assets_menu
        layout = main_widget.wid_scroll.saved_items_layout

        wid_poses = self.wut.list_layoutChildren(layout)
        text = wid_search.text().lower()
        user_sel = users_menu.currentText()
        char_sel = assets_menu.currentText()

        for i in range(len(wid_poses)):
            wid = wid_poses[i]
            parts = (wid.objectName().lower()).split('_')
            nameP = '_'.join(parts[2:])
            set_visible = False
            if user_sel in wid.objectName() or user_sel == 'ALL':
                menu_curr_text = assets_menu.currentText()
                if char_sel.lower() in nameP or menu_curr_text == 'ALL':
                    if text:
                        # s'il y a un espace en dernier...
                        parts = text.split(' ')
                        # on ne prend pas le dernier item de la list.
                        # Et on supprime les doublons s'il y en a
                        keysW = list(set((tx for tx in parts if tx)))
                        if all((keyword in nameP for keyword in keysW)):
                            set_visible = True
                    else:
                        set_visible = True

            wid.setVisible(set_visible)

    def reload_andFilterPoses(self, main_widget):
        self.reload_poses(main_widget)
        self.isolate_pose(main_widget)

    def fill_menuProject(self, menu, project_spec=''):
        menu.clear()
        data = self.get_existing_projects()
        self.wut.fill_comboBox(menu, '--  Choose Project  --', data, '')
        if data:
            project = ''
            if project_spec:
                project = project_spec
            self.wut.fill_comboBox(
                menu, '--  Choose Project  --', data, project)

    def fill_menuUser(self, menu, user_spec=''):
        if not menu:
            raise RuntimeError("menu '{}' seems empty.".format(menu))
        menu.clear()
        users_prefs_file_path = self.var.get_users_prefs_file_path()
        # user_prefs_file = self.var.get_user_pref_file()
        LOGGER.info(
            2, self.debug, 'users_prefs_file_path: {}'
            .format(users_prefs_file_path)
        )
        data = self.gut.read_JSONParameter(users_prefs_file_path, 'Users')
        if data:
            user = ''
            if user_spec:
                user = user_spec
            else:
                user = data[0]
            self.wut.fill_comboBox(menu, 'ALL', data, user)

    def fill_assets_menu(self, assets_menu, project, char_spec=''):
        assets_menu.clear()
        project_data_file = self.var.get_project_data_file_path(project)
        data = []
        if self.gut.check_fileEx(project_data_file):
            data = self.gut.read_JSONParameter(project_data_file, 'assets')
        else:
            print((
                "project_data_file '{}' doesn't exist."
                .format(project_data_file)))

        self.wut.fill_comboBox(assets_menu, 'ALL', data, 'ALL')

    def get_existing_projects(self):
        projects_data_path = self.var.get_projects_data_path()
        project_folders = self.gut.get_folders(projects_data_path)
        return project_folders

    def get_project_path(self, parent):
        path = self.define_folderPathFromWid(parent)
        if not path:
            return False

        parts = path.split('/')
        project_path = '/'.join(parts[:-1])
        return project_path

    def set_widgetVis(self, wid):
        state = wid.isVisible()
        if state:
            wid.setVisible(False)
        else:
            wid.setVisible(True)

    def closeBtn(self, window):
        window.close()
