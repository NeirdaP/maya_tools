from qtpy import QtCore, QtGui, QtWidgets

from ..spl_utilities_lib.spl_windowUtilities  import spl_windowUt        as wut
from ..spl_utilities_lib.spl_generalUtilities import spl_generalUt       as gut
from supa.tools.anim.spl.spl_globals import spl_globalVariables as var


class spl_addProjectDialog(QtWidgets.QDialog):
    def __init__(self, parent, ):
        self.parent   = parent
        self.user     = gut().get_user()
        self.godlike  = var().name_golikeUsers()

        super(spl_addProjectDialog, self).__init__(parent)
        self.w = 200
        self.h = 200
        self.setWindowTitle("Supa Pose Library - Add PROJECT")
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.resize(self.w, self.h)

        # Layouts
        self.layout_main = wut().create_QVBLayoutTop(self, self.w, 5)
        self.layout_main.setContentsMargins(5, 5, 5, 5)
        self.layout_mid  = QtWidgets.QVBoxLayout()
        self.layout_bot  = QtWidgets.QHBoxLayout()
        # Widgets
        self.line_proj   = QtWidgets.QLineEdit()
        if not gut().get_user() in var().name_golikeUsers():
            self.line_proj.setVisible(False)

        self.list_project= QtWidgets.QListWidget()
        self.list_project.setMinimumHeight(100)
        self.list_project.isSortingEnabled()
        self.list_project.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)

        self.btn_add     = QtWidgets.QPushButton('ADD')
        self.btn_cancel  = QtWidgets.QPushButton('CANCEL')
        # Sorting
        self.layout_main.addWidget(self.line_proj)

        self.layout_main.addLayout(self.layout_mid)
        self.layout_main.addLayout(self.layout_bot)

        self.layout_mid.addWidget(self.list_project)

        self.layout_bot.addWidget(self.btn_add)
        self.layout_bot.addWidget(self.btn_cancel)
        # Commands
        self.line_proj.returnPressed.connect(self.update_listFromText)

        self.list_project.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.list_project.customContextMenuRequested.connect(self.create_menuList)

        self.btn_add.clicked.connect(self.prepa_createProject)
        self.btn_cancel.clicked.connect(self.close)

        self.update_list(self.get_all_projects())

    def get_existingChar(self):
        data = gut().get_folders(var().path_base())
        return data

    def get_addedChar(self):
        added = []
        for index in range(self.list_project.count()):
            it = self.list_project.item(index)
            added.append(it.text())
        return added

    # UPDATE LIST WIDGETS
    # --- Add Char
    def get_all_projects(self):
        path_base   = var().path_projects_root()
        all_folders = gut().get_folders(path_base)
        exist       = self.get_existingChar()
        to_remove   = exist + var().name_not_a_project()
        folders     = []

        for f in all_folders:
            if f not in to_remove:
                folders.append(f)

        return folders

    def update_list(self, data):
        self.list_project.clear()
        for n in sorted(data):
            item = QtWidgets.QListWidgetItem(n)
            item.setTextAlignment(QtCore.Qt.AlignHCenter)
            self.list_project.addItem(item)

    def update_listFromText(self):
        name = self.line_proj.text()
        if name:
            self.update_listFromName(name)
            self.line_proj.clear()

    def update_listFromName(self, name):
        added = self.get_addedProject()
        if not name in added:
            added.append(name)

        self.update_list(added)

    def get_addedProject(self):
        added = []
        for index in range(self.list_project.count()):
            it = self.list_project.item(index)
            added.append(it.text())
        return added

    # --- Delete NAME
    def create_menuList(self):
        rightMenu = QtWidgets.QMenu()
        rightMenu.addAction('Delete', self.remove_char)
        rightMenu.addAction('Delete all', self.clear_listChar)
        rightMenu.exec_(QtGui.QCursor.pos())

    def remove_char(self):
        items = self.list_project.selectedItems()
        for it in items:
            self.list_project.takeItem(self.list_project.row(it))

    def clear_listChar(self):
        self.list_project.clear()

    ### CREATE CHAR
    def prepa_createProject(self):
        added = self.get_addedChar()
        exist = self.get_existingChar()
        for char in added:
            if char in exist:
                print(('%s Char "%s" already exists' % (var().balise_spl(),
                                                       char)))
            else:
                self.create_projectFolders(char)
        self.accept()

    def create_projectFolders(self, project):
        path_base = var().path_base()
        gut().create_folder(path_base + '/' + project)
        gut().create_folder(path_base + '/' + project + '/Posing')
        gut().create_folder(path_base + '/' + project + '/ANIM')
