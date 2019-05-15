from PySide import QtCore, QtGui

from animUI_window.animUI_command_lib.animUI_menuBarCmds       import animUI_menuBarCmds     as menuCmds
from animUI_window.animUI_utilities_lib.animUI_variables       import animUI_variables       as var
from animUI_window.animUI_utilities_lib.animUI_windowUtilities import animUI_windowUtilities as wut
from animUI_window.animUI_window_lib.animUI_charBtn            import animUI_charBtn         as charBtn

class animUI_menuBarWidget(QtGui.QWidget):
    def __init__(self, *args):
        '''
        Widget du top menu
        -> Preference, menu personnages, bouton pour activer le mode edit des shapes, refresh de la listes des personnages
        :param args:
        widget parent
        '''
        self.wid_main     = args[0]

        super(animUI_menuBarWidget, self).__init__()

        self.path_icon    = var().path_iconDefault() + '/mainUtilities_icons'
        self.icon_ON      = wut().create_icon(self.path_icon + '/animUI_mu_configON_pic.png')
        self.icon_OFF     = wut().create_icon(self.path_icon + '/animUI_mu_configOFF_pic.png')

        self.cBox_animBar = QtGui.QCheckBox('Show AnimBar')
        self.cBox_viewFBar= QtGui.QCheckBox('Show View Fit Options')
        self.cBox_tween   = QtGui.QCheckBox('Show Tween Machine')
        self.btn_pref     = wut().create_toolButton('Preferences', 100, 25)
        self.btn_char     = charBtn()
        self.btn_select   = wut().create_toolIconButton('', 25, 25, self.path_icon + '/animUI_mu_loadSelected_pic.png')
        self.btn_config   = wut().create_toolIconButton('', 25, 25, self.path_icon + '/animUI_mu_configOFF_pic.png')
        self.btn_reload   = wut().create_toolIconButton('', 25, 25, self.path_icon + '/animUI_mu_reload_pic.png')
        self.btn_love     = wut().create_toolIconButton('', 25, 25, self.path_icon + '/animUI_mu_spreadTheLove_pic.png') # to Delete

        self.layout_main  = QtGui.QHBoxLayout()
        self.setLayout(self.layout_main)

    def define_menuBar(self):
        lbl_lvlVis = QtGui.QLabel()
        lbl_lvlVis.setFixedSize(25,25)

        self.btn_config.setCheckable(True)

        menu_pref  = wut().add_menuToBtn(self.btn_pref)

        menu_char  = wut().add_menuToBtn(self.btn_char)
        menu_char.setMinimumWidth(130)
        # ---------------------------------------------------------
        self.layout_main.addWidget(self.btn_pref,   0, QtCore.Qt.AlignLeft)
        self.layout_main.addWidget(lbl_lvlVis,      0, QtCore.Qt.AlignLeft)
        self.layout_main.addWidget(self.btn_char,   0, QtCore.Qt.AlignLeft)
        self.layout_main.addWidget(self.btn_select, 0, QtCore.Qt.AlignLeft)
        self.layout_main.addWidget(self.btn_reload, 1, QtCore.Qt.AlignLeft)
        self.layout_main.addWidget(self.btn_love, 0, QtCore.Qt.AlignRight) # to delete
        self.layout_main.addWidget(self.btn_config, 0, QtCore.Qt.AlignRight)

        # ---------------------------------------------------------
        self.btn_select.clicked.connect(lambda : menuCmds().load_selected(self.wid_main))
        self.btn_reload.clicked.connect(lambda : self.reload_widgets(menu_char, self.wid_main.wid_photo.lbl_photo))
        self.btn_love.clicked.connect(self.spread_the_love) # to Delete
        # ---------------------------------------------------------
        menuCmds().fill_menuPref(self.wid_main, menu_pref)
        menuCmds().fill_menuChar(self.wid_main, menu_char)

    def spread_the_love(self):
        try:
            stl_path = 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/SpreadTheLove'
            import sys
            sys.path.append(stl_path)
            import stl_mainDialog_call
            stl_mainDialog_call.run()
        except:
            pass

    def reload_widgets(self, menu_char, lbl_photo):
        menuCmds().fill_menuChar(self.wid_main, menu_char)
        self.wid_main.wid_view.change_asset()