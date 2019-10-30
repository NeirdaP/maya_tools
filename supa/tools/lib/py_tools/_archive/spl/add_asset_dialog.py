from qtpy import QtCore, QtGui

from supa.tools.lib.py_tools.spl import spl_windowUtilities
from supa.tools.lib.py_tools.spl import spl_generalUtilities
from supa.tools.lib.py_tools.spl import spl_mayaUtilities
from supa.tools.lib.py_tools.spl import parameters
from supa.tools.lib.py_tools.spl import spl_commands

# reload(spl_windowUtilities)
# reload(spl_generalUtilities)
# reload(spl_mayaUtilities)
# reload(parameters)
# reload(spl_commands)


class addAssetDialog(QtWidgets.QDialog):
    def __init__(self, parent):
        super(addAssetDialog, self).__init__(parent)

        self.wut = spl_windowUtilities.SplWindowUt()
        self.gut = spl_generalUtilities.SplGeneralUt()
        self.mut = spl_mayaUtilities.SplMayaUt()
        self.var = parameters.Parameters()
        # self.cmdSPL = spl_commands.SplCommands()
        self.parent = parent
        self.user = self.gut.get_user()
        self.godlike = self.var.get_admin_users()

        self.w = 200
        self.h = 200
        self.setWindowTitle("Supa Pose Library - Add Character")
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setFixedSize(self.w, self.h)

        # Layouts
        self.layout_main = self.wut.create_QVBLayoutTop(self, self.w, 5)
        self.layout_main.setContentsMargins(5, 5, 5, 5)
        self.layout_top = QtWidgets.QHBoxLayout()
        self.layout_mid = QtWidgets.QVBoxLayout()
        self.layout_bot = QtWidgets.QHBoxLayout()
        # Widgets
        self.line_char = QtWidgets.QLineEdit()
        self.btn_char = QtWidgets.QPushButton('Add Selected')
        self.btn_char.setFixedWidth(self.w / 2)

        self.list_chars = QtWidgets.QListWidget()
        self.list_chars.setMinimumHeight(100)
        self.list_chars.isSortingEnabled()
        self.list_chars.setSelectionMode(
            QtWidgets.QAbstractItemView.ExtendedSelection)

        self.btn_add = QtWidgets.QPushButton('ADD')
        self.btn_cancel = QtWidgets.QPushButton('CANCEL')
        # Sorting
        self.layout_main.addLayout(self.layout_top)
        self.layout_main.addLayout(self.layout_mid)
        self.layout_main.addLayout(self.layout_bot)

        self.layout_top.addWidget(self.line_char)
        self.layout_top.addWidget(self.btn_char)

        self.layout_mid.addWidget(self.list_chars)

        self.layout_bot.addWidget(self.btn_add)
        self.layout_bot.addWidget(self.btn_cancel)
        # Commands
        self.clean_widgets()

        self.line_char.returnPressed.connect(self.update_listFromText)
        self.btn_char.clicked.connect(self.update_listFromSel)

        self.list_chars.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.list_chars.customContextMenuRequested.connect(
            self.create_menuList)

        self.btn_add.clicked.connect(self.add_asset)
        self.btn_cancel.clicked.connect(self.close)

        # PARAMETERS
        self.parameter_assets = 'assets'

    def clean_widgets(self):
        if self.user not in self.godlike:
            self.line_char.setVisible(False)

    def get_existingChar(self, filepath):
        data = []
        if self.gut.check_fileEx(filepath):
            data = self.gut.read_JSONParameter(
                filepath, self.parameter_assets)
        return data

    def get_selection(self):
        chars = self.mut.get_selectedCharNS()
        if not chars:
            chars = [self.mut.get_asset_from_sn()]
        return chars

    def get_added_assets(self):
        added_assets = []
        for index in range(self.list_chars.count()):
            it = self.list_chars.item(index)
            added_assets.append(it.text())
        return added_assets

    # UPDATE LIST WIDGETS
    # --- Add Char
    def update_listFromSel(self):
        sel = self.get_selection()

        for obj in sel:
            self.update_listFromName(obj)

    def update_listFromText(self):
        name = self.line_char.text()
        if name:
            self.update_listFromName(name)

    def update_listFromName(self, name):
        added = self.get_added_assets()
        if name not in added:
            added.append(name)

        self.update_list(added)
        self.line_char.clear()

    def update_list(self, data):
        self.list_chars.clear()
        for n in sorted(data):
            item = QtWidgets.QListWidgetItem(n)
            item.setTextAlignment(QtCore.Qt.AlignHCenter)
            self.list_chars.addItem(item)

    # --- Delete Char
    def create_menuList(self):
        rightMenu = QtGui.QMenu()
        rightMenu.addAction('Delete', self.remove_char)
        rightMenu.addAction('Delete all', self.clear_listChar)
        rightMenu.exec_(QtGui.QCursor.pos())

    def remove_char(self):
        items = self.list_chars.selectedItems()
        for it in items:
            self.list_chars.takeItem(self.list_chars.row(it))

    def clear_listChar(self):
        self.list_chars.clear()

    def add_asset(self):
        '''
        Add an asset to a project's assets list
        '''
        projects_menu = wid_parent.wid_project.projects_menu
        project = projects_menu.currentText()
        project_data_file_path = self.var.get_project_data_file_path(project)

        added = self.get_added_assets()
        existing_assets = self.get_existingChar(project_data_file_path)
        assets_to_add = []
        for c in added:
            if c in existing_assets:
                print 'Char "%s" already exists' % (c,)
            else:
                assets_to_add.append(c)

        updated_assets = existing_assets + assets_to_add
        data = {self.parameter_assets: updated_assets}

        self.gut.write_JSONfile(data, project_data_file_path)

        print "{} Added assets: '{}'".format(
            self.var.balise_spl(), assets_to_add)

        print (
            "{} File: '{}'"
            .format(self.var.balise_spl(), project_data_file_path))

        spl_commands.SplCommands().fill_assets_menu(
            self.parent.assets_menu, self.parent.parent)

        self.close()
