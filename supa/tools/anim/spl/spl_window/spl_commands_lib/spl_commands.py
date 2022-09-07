from ..spl_utilities_lib.spl_windowUtilities         import spl_windowUt        as wut
from ..spl_utilities_lib.spl_generalUtilities        import spl_generalUt       as gut
from supa.tools.anim.spl.spl_globals import spl_globalVariables as var
from ..spl_window_lib.spl_mainDialog_lib.spl_widPose import spl_widPose         as widPose


class spl_commands:
    def define_folderPathFromWid(self, wid_parent):
        btn_modePose = wid_parent.menuBar.btn_modePose
        menu_project = wid_parent.wid_project.menu_project
        # On reccupere les donnees des widgets
        modePose = btn_modePose.text()
        project  = menu_project.currentText()
        # On load les path de base
        path_base = var().path_base()
        path_mode = var().path_spl(project, modePose)

        project_id    = menu_project.currentIndex()
        if project_id == 0: # Retourne faux si l'un des menus n'est pas sette correctement
            return False
        else:
            path = '/'.join([path_base, path_mode])
            return path

    def reload_poses(self, wid_parent):
        layout       = wid_parent.wid_scroll.layout_poses

        path = self.define_folderPathFromWid(wid_parent)
        if path:
            print(('%s RELOAD PROJECT  from  %s' % (var().balise_spl(), path)))
            self.fill_poses(path, wid_parent)
        else:
            wut().clear_layout(layout)
            print(('%s You must choose a project' % (var().balise_spl(),)))

    def fill_poses(self, path, wid_parent):
        menu_users = wid_parent.wid_project.menu_users
        layout     = wid_parent.wid_scroll.layout_poses
        wut().clear_layout(layout)

        allFiles   = gut().get_allFilesWPath(path, 'json')

        for i in range(len(allFiles)):
            parts = allFiles[i].split('\\')
            fName = parts[-1]
            name  = fName.split('.')[0]
            w     = 200
            wid   = widPose(wid_parent, path, name, w, fName, menu_users)

            layout.addWidget(wid)

    def isolate_pose(sel, wid_parent):
        wid_search = wid_parent.wid_search.wid_lineSearch
        menu_users = wid_parent.wid_project.menu_users
        menu_chars = wid_parent.wid_project.menu_chars
        layout     = wid_parent.wid_scroll.layout_poses

        wid_poses  = wut().list_layoutChildren(layout)
        text       = wid_search.text().lower()
        user_sel   = menu_users.currentText()
        char_sel   = menu_chars.currentText()

        for i in range(len(wid_poses)):
            wid = wid_poses[i]
            parts = (wid.objectName().lower()).split('_')
            nameP = '_'.join(parts[2:])
            set_visible = False
            if user_sel in wid.objectName() or user_sel == 'ALL':
                if char_sel.lower() in nameP or menu_chars.currentText() == 'ALL':
                    if text:
                        parts = text.split(' ')  # ------------------------ s'il y a un espace en dernier...
                        keysW = list(set((tx for tx in parts if tx)))  # -- on ne prend pas le dernier item de la list. Et on supprime les doublons s'il y en a
                        if all((keyword in nameP for keyword in keysW)):
                            set_visible = True
                    else:
                        set_visible = True

            wid.setVisible(set_visible)

        # if text:
        #     parts = text.split(' ') #------------------------ s'il y a un espace en dernier...
        #     keysW  = list(set((tx for tx in parts if tx))) #-- on ne prend pas le dernier item de la list. Et on supprime les doublons s'il y en a
        #     for i in range(len(wid_poses)):
        #         wid   = wid_poses[i]
        #         parts = (wid.objectName().lower()).split('_')
        #         nameP = '_'.join(parts[2:])
        #         set_visible = False
        #         if user_sel in wid.objectName() or user_sel == 'ALL':
        #             if menu_chars.currentText() in nameP  or  menu_chars.currentText() == 'ALL':
        #                 if all((keyword in nameP for keyword in keysW)):
        #                     set_visible = True
        #
        #         wid.setVisible(set_visible)
        # else:
        #     for i in range(len(wid_poses)):
        #         if user_sel in wid_poses[i].objectName() or  user_sel == 'ALL':
        #             wid_poses[i].setVisible(True)
        #         else:
        #             wid_poses[i].setVisible(False)

    def reload_andFilterPoses(self, wid_parent):
        self.reload_poses(wid_parent)
        self.isolate_pose(wid_parent)


    def fill_menuProject(self, menu, project_spec=''):
        menu.clear()
        data     = self.get_existingChars()
        wut().fill_comboBox(menu, '--  Choose Project  --', data, '')
        if data:
            project = ''
            if project_spec:
                project = project_spec
            wut().fill_comboBox(menu, '--  Choose Project  --', data, project)

    def fill_menuUser(self, menu, user_spec=''):
        menu.clear()
        data     = gut().read_JSONParameter(var().path_usersPrefs(), 'Users')
        if data:
            user = ''
            if user_spec:
                user = user_spec
            else:
                user = data[0]
            wut().fill_comboBox(menu, 'ALL', data, user)

    def fill_menuChars(self, menu, parent, char_spec=''):
        menu.clear()
        filepath = self.get_project_data_file(parent)
        data = []
        if gut().check_fileEx(filepath):
            data     = gut().read_JSONParameter(filepath, 'characters')

        wut().fill_comboBox(menu, 'ALL', data, 'ALL')

    def get_existingChars(self):
        list_dir = gut().get_folders(var().path_base())
        print((var().path_base(), list_dir))
        return list_dir

    def get_project_path(self, parent):
        path         = self.define_folderPathFromWid(parent)
        if not path:
            return False
        
        parts        = path.split('/')
        project_path = '/'.join(parts[:-1])
        return project_path

    def get_project_data_file(self, parent):
        filepath  = '%s/project_data.json' % (self.get_project_path(parent),)
        return filepath

    def set_widgetVis(self, wid):
        state = wid.isVisible()
        if state:
            wid.setVisible(False)
        else:
            wid.setVisible(True)

    def closeBtn(self, window):
        window.close()

