from qtpy import QtCore, QtGui, QtWidgets

from ..spl_utilities_lib.spl_windowUtilities  import spl_windowUt        as wut
from ..spl_utilities_lib.spl_generalUtilities import spl_generalUt       as gut
from ..spl_utilities_lib.spl_mayaUtilities    import spl_mayaUt          as mut
from supa.tools.anim.spl.spl_globals import spl_globalVariables as var
from ..spl_commands_lib.spl_commands          import spl_commands        as cmdSPL


class spl_addCharDialog(QtWidgets.QDialog):
    def __init__(self, parent):
        self.parent   = parent
        self.user     = gut().get_user()
        self.godlike  = var().name_golikeUsers()

        super(spl_addCharDialog, self).__init__(parent)
        self.w = 200
        self.h = 200
        self.setWindowTitle("Supa Pose Library - Add Character")
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setFixedSize(self.w, self.h)

        # Layouts
        self.layout_main = wut().create_QVBLayoutTop(self, self.w, 5)
        self.layout_main.setContentsMargins(5, 5, 5, 5)
        self.layout_top  = QtWidgets.QHBoxLayout()
        self.layout_mid  = QtWidgets.QVBoxLayout()
        self.layout_bot  = QtWidgets.QHBoxLayout()
        # Widgets
        self.line_char   = QtWidgets.QLineEdit()
        self.btn_char    = QtWidgets.QPushButton('Add Selected')
        self.btn_char.setFixedWidth(self.w/2)

        self.list_chars  = QtWidgets.QListWidget()
        self.list_chars.setMinimumHeight(100)
        self.list_chars.isSortingEnabled()
        self.list_chars.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)

        self.btn_add     = QtWidgets.QPushButton('ADD')
        self.btn_cancel  = QtWidgets.QPushButton('CANCEL')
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
        self.list_chars.customContextMenuRequested.connect(self.create_menuList)

        self.btn_add.clicked.connect(self.add_character)
        self.btn_cancel.clicked.connect(self.close)


        # PARAMETERS
        self.parameter_characters = 'characters'

    def clean_widgets(self):
        if not self.user in self.godlike:
            self.line_char.setVisible(False)

    def get_existingChar(self, filepath):
        data = []
        if gut().check_fileEx(filepath):
            data = gut().read_JSONParameter(filepath, self.parameter_characters)
        return data

    def get_selection(self):
        chars = mut().get_selectedCharNS()
        if not chars:
            chars = [mut().get_asset_from_sn()]
        return chars

    def get_addedChar(self):
        added = []
        for index in range(self.list_chars.count()):
            it = self.list_chars.item(index)
            added.append(it.text())
        return added

    #### UPDATE LIST WIDGETS
    # --- Add Char
    def update_listFromSel(self):
        sel = self.get_selection()

        for obj in sel:
            self.update_listFromName(obj)

    def update_listFromText(self):
        name  = self.line_char.text()
        if name:
            self.update_listFromName(name)

    def update_listFromName(self, name):
        added = self.get_addedChar()
        if not name in added:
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
        rightMenu = QtWidgets.QMenu()
        rightMenu.addAction('Delete', self.remove_char)
        rightMenu.addAction('Delete all', self.clear_listChar)
        rightMenu.exec_(QtGui.QCursor.pos())

    def remove_char(self):
        items = self.list_chars.selectedItems()
        for it in items:
            self.list_chars.takeItem(self.list_chars.row(it))

    def clear_listChar(self):
        self.list_chars.clear()

    ### CREATE CHAR
    def add_character(self):
        filepath = cmdSPL().get_project_data_file(self.parent.parent)

        added = self.get_addedChar()
        exist = self.get_existingChar(filepath)
        to_create = []
        for c in added:
            if c in exist:
                print('Char "%s" already exists' % (c,))
            else:
                to_create.append(c)

        new_list = exist + to_create
        data     = {self.parameter_characters : new_list}

        gut().write_JSONfile(data, filepath)

        print('%s Added characters  :  %s' % (var().balise_spl(), to_create))
        print('%s File  :  %s' % (var().balise_spl(), filepath))

        cmdSPL().fill_menuChars(self.parent.menu_chars, self.parent.parent)

        self.close()