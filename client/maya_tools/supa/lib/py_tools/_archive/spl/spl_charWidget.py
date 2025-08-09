from qtpy import QtGui, QtWidgets
# from qtpy import QtCore

from maya_tools.supa.lib.py_tools.spl import (
    spl_windowUtilities, parameters, spl_generalUtilities,
    spl_mayaUtilities, spl_commands, spl_addProjectDialog, add_asset_dialog,
    spl_poseDialog)

# reload(spl_windowUtilities)
# reload(parameters)
# reload(spl_generalUtilities)
# reload(spl_mayaUtilities)
# reload(spl_commands)
# reload(spl_addProjectDialog)
# reload(add_asset_dialog)
# reload(spl_poseDialog)


class SplCharWidget(QtWidgets.QWidget):
    '''
    Widget that's on top of the Supa Pose Library Window
    Contains settings like User, Project, Character and a 'Save Data' button
    '''

    def __init__(self, main_widget):
        super(SplCharWidget, self).__init__(main_widget)

        self.main_widget = main_widget
        self.size_wh = self.main_widget.size()

        self.wut = spl_windowUtilities.SplWindowUt()
        self.var = parameters.Parameters()
        self.gut = spl_generalUtilities.SplGeneralUt()
        self.mut = spl_mayaUtilities.SplMayaUt()

        # Save Data button
        save_data_button_color = [100, 255, 100]
        self.save_data_button = self.wut.create_buttonColored(
            'Save Data', save_data_button_color, 'black')
        self.save_data_button.clicked.connect(self.save_anim_data)

        # Main Layout
        main_layout = QtWidgets.QVBoxLayout()
        main_layout.addWidget(self.create_settings_layout())
        main_layout.addWidget(self.save_data_button)
        main_layout.addWidget(self.create_saved_data_layout())

        # self.layout_main = self.wut.create_QHBLayoutTop(
        #     self, self.size_wh.width())

        # Layout LEFT
        # self.left_widget = QtWidgets.QWidget()
        # self.layout_left = self.wut.create_QVBLayoutTop(
        #     self.left_widget, 60, 22)
        # self.layout_left.setContentsMargins(10, 3, 0, 0)
        # self.layout_left.addWidget(QtWidgets.QLabel('Project'))
        # self.layout_left.addWidget(QtWidgets.QLabel('User'))
        # self.layout_left.addWidget(QtWidgets.QLabel('Character'))

        # # Layout MID
        # self.mid_widget = QtWidgets.QWidget()
        # self.layout_wid = self.wut.create_QVBLayoutTop(
        #     self.mid_widget, 180, 15)

        # self.layout_wid.addWidget(QtWidgets.QLabel())

        # Layout RIGHT
        self.right_widget = QtWidgets.QWidget()
        self.layout_right = self.wut.create_QVBLayoutTop(
            self.right_widget, 100, 12)

        # settings_layout.addWidget(self.left_widget)
        # settings_layout.addWidget(self.mid_widget)
        # settings_layout.addWidget(self.right_widget)

        self.setLayout(main_layout)

    def add_project(self):
        dial = spl_addProjectDialog.SplAddProjectDialog(self.main_widget)
        res = dial.exec_()
        if res == dial.Accepted:
            spl_commands.SplCommands().fill_menuProject(self.projects_menu)
            print('{} ADDED PROJECT(S)'.format(self.var.balise_spl()))

    def add_user(self):
        current_user = self.gut.get_user()
        filepath = self.var.get_users_prefs_file_path()
        data = self.gut.read_JSONfile(filepath)
        list_users = data['Users']

        if current_user not in list_users:
            dial = spl_windowUtilities.SplConfirmDialog(
                self.main_widget,
                'Do you want to create user:\n{}'.format(current_user))
            res = dial.exec_()
            if res == dial.Accepted:
                list_users.append(current_user)
                data['Users'] = list_users
                self.gut.write_JSONfile(data, filepath)
                print((
                    '{} ADDED USER  : {}'
                    .format(self.var.balise_spl(), current_user)))

                spl_commands.SplCommands().fill_menuUser(self.users_menu)
        elif current_user in list_users:
            self.wut.createWinError(
                self.main_widget,
                'User {} is already registered'.format(current_user))

    def add_character(self):
        dial = add_asset_dialog.addAssetDialog(self)
        dial.show()

    def get_selected_user(self):
        return self.users_menu.currentText()

    def get_selected_project(self):
        print('get_selected_project()...')
        return self.projects_menu.currentText()

    def get_selected_asset(self):
        return self.assets_menu.currentText()

    def create_setting_labels_widget(self):
        label_settings_widget = QtWidgets.QWidget()
        label_settings_layout = QtWidgets.QVBoxLayout()
        user_label = QtWidgets.QLabel('User')
        project_label = QtWidgets.QLabel('Project')
        character_label = QtWidgets.QLabel('Character')
        label_settings_layout.addWidget(user_label)
        label_settings_layout.addWidget(project_label)
        label_settings_layout.addWidget(character_label)
        label_settings_widget.setLayout(label_settings_layout)
        return label_settings_widget

    def create_setting_menus_widget(self):
        setting_menus_widget = QtWidgets.QWidget()
        setting_menus_layout = QtWidgets.QVBoxLayout()
        self.users_menu = self.wut.create_scrollMenu()
        self.projects_menu = self.wut.create_scrollMenu()
        self.assets_menu = self.wut.create_scrollMenu()
        setting_menus_layout.addWidget(self.users_menu)
        setting_menus_layout.addWidget(self.projects_menu)
        setting_menus_layout.addWidget(self.assets_menu)
        setting_menus_widget.setLayout(setting_menus_layout)
        return setting_menus_widget

    def create_setting_buttons_widget(self):
        setting_buttons_widget = QtWidgets.QWidget()
        setting_buttons_layout = QtWidgets.QVBoxLayout()
        self.add_user_button = QtWidgets.QPushButton('Add User')
        self.add_project_button = QtWidgets.QPushButton('Add Project')
        self.add_asset_button = QtWidgets.QPushButton('Add Asset')

        self.add_user_button.clicked.connect(self.add_user)
        self.add_project_button.clicked.connect(self.add_project)
        self.add_asset_button.clicked.connect(self.add_character)

        setting_buttons_layout.addWidget(self.add_user_button)
        setting_buttons_layout.addWidget(self.add_project_button)
        setting_buttons_layout.addWidget(self.add_asset_button)

        setting_buttons_widget.setLayout(setting_buttons_layout)
        return setting_buttons_widget

    def create_settings_layout(self):
        # settings_group_box
        settings_group_box = QtWidgets.QGroupBox("Settings")
        settings_layout = QtWidgets.QHBoxLayout()
        settings_layout.addWidget(self.create_setting_labels_widget())
        settings_layout.addWidget(self.create_setting_menus_widget())
        settings_layout.addWidget(self.create_setting_buttons_widget())
        # settings_layout.addWidget(self.save_data_button)
        settings_group_box.setLayout(settings_layout)
        return settings_group_box

    def create_saved_data_layout(self):
        # saved_data_group_box
        saved_data_group_box = QtWidgets.QGroupBox("Saved Data")
        saved_data_layout = QtWidgets.QHBoxLayout()
        # saved_data_layout.addWidget(self.create_setting_labels_widget())
        # saved_data_layout.addWidget(self.create_setting_menus_widget())
        # saved_data_layout.addWidget(self.create_setting_buttons_widget())
        saved_data_group_box.setLayout(saved_data_layout)
        return saved_data_group_box

    def create_widget(self):
        spl_commands.SplCommands().fill_menuProject(
            self.projects_menu, project_spec=self.get_actual_project())
        spl_commands.SplCommands().fill_menuUser(
            self.users_menu, user_spec=self.gut.get_user())
        spl_commands.SplCommands().fill_assets_menu(
            self.assets_menu, self.main_widget.get_selected_project())

        self.projects_menu.currentIndexChanged.connect(self.reload_poses)
        self.users_menu.currentIndexChanged.connect(self.filter_poses)
        self.assets_menu.currentIndexChanged.connect(self.filter_poses)

    def get_actual_project(self):
        project = self.mut.get_project_from_sn()
        return project

    def save_anim_data(self):
        current_user = self.gut.get_user()
        allowed = self.var.get_allowed_users(current_user)
        user_sel = self.users_menu.currentText()

        if user_sel not in allowed:
            self.wut.createWinError(
                self.main_widget, 'You are not allowed to create pose with '
                'user name: {}'
                .format(user_sel)
            )
        elif not self.mut.selection():
            self.wut.createWinError(self.main_widget, 'Nothing is selected !')
        else:
            path = spl_commands.SplCommands().define_folderPathFromWid(
                self.main_widget)

            if path:
                name_users = []
                users_prefs_file_path = self.var.get_users_prefs_file_path()
                if current_user in self.var.get_lead_users():
                    name_users = self.gut.read_JSONParameter(
                        users_prefs_file_path, 'Users')
                else:
                    name_users = self.var.get_allowed_registered_users(
                        current_user)
                # Only wonder_users can save under anyone's name
                createPoseDial = spl_poseDialog.SplPoseDialog(
                    self.main_widget, self, 'Create',
                    self.main_widget.menuBar.mode_button.text(),
                    spl_commands.SplCommands().get_existing_projects(),
                    name_users)
                res = createPoseDial.exec_()
                if res == createPoseDial.Accepted:
                    self.reload_poses()
            else:
                self.wut.createWinError(
                    self.main_widget, 'You must choose a project.')

    def reload_poses(self):
        spl_commands.SplCommands().reload_poses(main_widget=self.main_widget)
        self.filter_poses()
        spl_commands.SplCommands().fill_assets_menu(
            self.assets_menu, self.main_widget.get_selected_project())

    def filter_poses(self):
        spl_commands.SplCommands().isolate_pose(self.main_widget)
