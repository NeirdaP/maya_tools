import os, sys

def import_commands():
    this_path = os.path.dirname(__file__)
    path_UI   = this_path.replace('commands_utilities\\minus_commands', '')
    if not path_UI in sys.path:
        sys.path.append(path_UI)
import_commands()

import window_utilities.UI_premade.basic_forMayaDialog as basic_forMayaDialog
import window_utilities.comboBox as comboBox
import minus_tangentKey

reload (basic_forMayaDialog)
reload(comboBox)
reload(minus_tangentKey)

from PySide import QtGui, QtCore


class minus_tangentKey_dialog(basic_forMayaDialog.basic_forMayaDialog):
    def declare_commands(self):
        self.tanCmds = minus_tangentKey.minus_tangentKey()

    def _build(self):
        self.declare_toolName('minus_tangentKey_dial')
        self._clean_before_openning()
        self.setObjectName(self.toolName)
        self.declare_commands()

        self.setWindowTitle('Minus  -  Tangent Key define')
        self.setFixedSize(150, 150)
        self.layout_main.setContentsMargins(10, 15, 10, 10)
        self.layout_main.setSpacing(15)

        #### BUILDING ...
        # Default in tangent
        self.menu_inTan  = comboBox.comboBox().create_comboBox()
        self.menu_outTan = comboBox.comboBox().create_comboBox()

        self.layout_main.addWidget(QtGui.QLabel('Default  IN  tangent'))
        self.layout_main.addWidget(self.menu_inTan)
        self.layout_main.addWidget(QtGui.QLabel('Default  OUT tangent'))
        self.layout_main.addWidget(self.menu_outTan)

        self.create_menu()
        self.action_menu(self.menu_inTan, 'auto')
        self.action_menu(self.menu_outTan, 'auto')

    def fill_menu(self, menu, list_tan):
        menu.clear()
        if list_tan:
            menu.addItems(list_tan)
            comboBox.comboBox().set_centerComboBox(menu)
            comboBox.comboBox().set_itemComboBox(menu, list_tan[0])

    def action_menu(self, cbbox, modeTan):
        name = cbbox.currentText()
        print 'change %s mode to %s' % (modeTan, name)
        self.tanCmds.set_default_tangent(modeTan, name)

    def create_menu(self):
        self.fill_menu(self.menu_inTan,  self.tanCmds.inTangentTypes)
        self.fill_menu(self.menu_outTan, self.tanCmds.outTangentTypes)

        self.menu_inTan.currentIndexChanged.connect(lambda : self.action_menu(self.menu_inTan, self.tanCmds.var_inTan))
        self.menu_outTan.currentIndexChanged.connect(lambda: self.action_menu(self.menu_outTan, self.tanCmds.var_outTan))