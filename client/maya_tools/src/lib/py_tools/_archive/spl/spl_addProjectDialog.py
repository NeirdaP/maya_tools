from qtpy import QtCore, QtGui
import os

from maya_tools.src.lib.py_tools.spl import spl_windowUtilities
from maya_tools.src.lib.py_tools.spl import spl_generalUtilities
from maya_tools.src.lib.py_tools.spl import parameters
import supa.lib.py_tools.debug_lib as dg

# reload(spl_windowUtilities)
# reload(spl_generalUtilities)
# reload(parameters)
# reload(dg)

# from spl_window.spl_utilities_lib.spl_windowUtilities import \
# spl_windowUt as wut
# from spl_window.spl_utilities_lib.spl_generalUtilities import \
# spl_generalUt as gut
# from spl_window.spl_utilities_lib.parameters import \
# parameters as var


class SplAddProjectDialog(QtWidgets.QDialog):
    def __init__(self, parent):
        self.parent = parent
        super(SplAddProjectDialog, self).__init__(parent)

        self.debug = 1

        self.wut = spl_windowUtilities.SplWindowUt()
        self.gut = spl_generalUtilities.SplGeneralUt()
        self.var = parameters.Parameters()

        self.user = self.gut.get_user()
        self.godlike = self.var.get_admin_users()

        self.w = 200
        self.h = 200
        self.setWindowTitle("Supa Pose Library - Add PROJECT")
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.resize(self.w, self.h)

        # Layouts
        self.layout_main = self.wut.create_QVBLayoutTop(self, self.w, 5)
        self.layout_main.setContentsMargins(5, 5, 5, 5)
        self.layout_mid = QtWidgets.QVBoxLayout()
        self.layout_bot = QtWidgets.QHBoxLayout()
        # Widgets
        self.line_proj = QtWidgets.QLineEdit()
        if not self.gut.get_user() in self.var.get_admin_users():
            self.line_proj.setVisible(False)

        self.projects_qlist = QtWidgets.QListWidget()
        self.projects_qlist.setMinimumHeight(100)
        self.projects_qlist.isSortingEnabled()
        self.projects_qlist.setSelectionMode(
            QtWidgets.QAbstractItemView.ExtendedSelection)
        self.projects_qlist.itemClicked.connect(
            self.update_selected_project)

        self.btn_add = QtWidgets.QPushButton('ADD')
        self.btn_cancel = QtWidgets.QPushButton('CANCEL')
        # Sorting
        self.layout_main.addWidget(self.line_proj)

        self.layout_main.addLayout(self.layout_mid)
        self.layout_main.addLayout(self.layout_bot)

        self.layout_mid.addWidget(self.projects_qlist)

        self.layout_bot.addWidget(self.btn_add)
        self.layout_bot.addWidget(self.btn_cancel)
        # Commands
        self.line_proj.returnPressed.connect(self.update_listFromText)

        self.projects_qlist.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.projects_qlist.customContextMenuRequested.connect(
            self.create_menuList)

        self.btn_add.clicked.connect(self.prepa_createProject)
        self.btn_cancel.clicked.connect(self.close)

        self.update_list(self.get_all_projects())

    def update_selected_project(self, project_qaction):
        print("project_qaction: {}".format(project_qaction))
        print("project_qaction.text(): {}".format(project_qaction.text()))
        self.selected_project = project_qaction.text()
        print('self.selected_project: {}'.format(self.selected_project))

    def get_existing_projects(self):
        data_path = self.var.get_projects_data_path()
        # 'L:/SCRIPTBANK/Maya/SetupLIB/den_of_cthulhu/PREF_files/SPL'
        project_folders = self.gut.get_folders(data_path)
        return project_folders

    def get_addedChar(self):
        added = []
        for index in range(self.projects_qlist.count()):
            it = self.projects_qlist.item(index)
            added.append(it.text())
        return added

    # UPDATE LIST WIDGETS
    # --- Add Char
    def get_all_projects(self):
        path_base = self.var.get_root_project_path()
        all_folders = self.gut.get_folders(path_base)
        exist = self.get_existing_projects()
        to_remove = exist + self.var.name_not_a_project()
        folders = []

        for f in all_folders:
            if f not in to_remove:
                folders.append(f)

        return folders

    def update_list(self, data):
        self.projects_qlist.clear()
        for n in sorted(data):
            item = QtWidgets.QListWidgetItem(n)
            item.setTextAlignment(QtCore.Qt.AlignHCenter)
            self.projects_qlist.addItem(item)

    def update_listFromText(self):
        name = self.line_proj.text()
        if name:
            self.update_listFromName(name)
            self.line_proj.clear()

    def update_listFromName(self, name):
        added = self.get_addedProject()
        if name not in added:
            added.append(name)

        self.update_list(added)

    def get_addedProject(self):
        added = []
        for index in range(self.projects_qlist.count()):
            it = self.projects_qlist.item(index)
            added.append(it.text())
        return added

    # --- Delete NAME
    def create_menuList(self):
        rightMenu = QtGui.QMenu()
        rightMenu.addAction('Delete', self.remove_char)
        rightMenu.addAction('Delete all', self.clear_listChar)
        rightMenu.exec_(QtGui.QCursor.pos())

    def remove_char(self):
        items = self.projects_qlist.selectedItems()
        for it in items:
            self.projects_qlist.takeItem(self.projects_qlist.row(it))

    def clear_listChar(self):
        self.projects_qlist.clear()

    # CREATE PROJECT
    def prepa_createProject(self):
        all_projects = self.get_addedChar()
        # for project in all_projects:
        existing_projects = self.get_existing_projects()
        project = self.selected_project
        if project:
            if project in existing_projects:
                print((
                    '{} Char "{}" already exists'
                    .format(self.var.balise_spl(), project)))
            else:
                self.create_projectFolders(project)

        self.selected_project = None
        self.accept()

    def create_projectFolders(self, project):
        LOGGER.info(2, self.debug, 'create_projectFolders({})...'.format(project))
        LOGGER.info(2, self.debug, 'project: {}'.format(project))

        path_base = self.var.get_data_path()
        project_path = os.path.join(path_base, project)
        posing_path = os.path.join(project_path, 'Posing')
        anim_path = os.path.join(project_path, 'Anim')

        self.gut.create_folder(project_path)
        self.gut.create_folder(posing_path)
        self.gut.create_folder(anim_path)
