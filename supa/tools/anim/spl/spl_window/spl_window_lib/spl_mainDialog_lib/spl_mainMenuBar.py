from PySide import QtCore, QtGui


from spl_window.spl_utilities_lib.spl_windowUtilities import spl_windowUt as wut
from spl_window.spl_utilities_lib.spl_globalVariables import spl_globalVariables as var
from spl_window.spl_commands_lib.spl_commands         import spl_commands as cmdSPL

class spl_mainMenuBar(QtGui.QWidget):
    def __init__(self, *args):
        self.parent       = args[0]
        super(spl_mainMenuBar, self).__init__(None)
        self.size_wh      = self.parent.size()
        self.layout_main  = wut().create_QHBLayoutTop(self, self.size_wh.width())
        path_icon = var().path_iconDefault()

        # Widget
        self.btn_modePose = wut().create_toolButton('', 100, 25)
        self.btn_reload   = wut().create_toolIconButton('R', 25, 25, path_icon + '/animUI_icons/mainUtilities_icons/animUI_mu_reload_pic.png')

        path_iconFolder   = var().path_presetUI()
        self.icon_anim    = QtGui.QIcon()
        self.icon_anim.addPixmap(QtGui.QPixmap(path_iconFolder + '/spl_animIcon.png'))
        self.icon_pose    = QtGui.QIcon()
        self.icon_pose.addPixmap(QtGui.QPixmap(path_iconFolder + '/spl_controllerIcon.png'))

        self.btn_modePose.setToolButtonStyle(QtCore.Qt.ToolButtonTextBesideIcon)

        self.layout_main.addWidget(self.btn_modePose, 0, QtCore.Qt.AlignLeft)
        self.layout_main.addWidget(self.btn_reload,   1, QtCore.Qt.AlignLeft)

    def create_widget(self):
        self.create_menuModePose()
        self.define_modePose('Posing')

        self.btn_reload.clicked.connect(lambda : cmdSPL().reload_andFilterPoses(self.parent))

    def create_menuModePose(self):
        menu_profile = QtGui.QMenu()
        self.btn_modePose.setMenu(menu_profile)
        self.btn_modePose.setPopupMode(QtGui.QToolButton.InstantPopup)

        menu_profile.addAction(self.icon_pose, 'Posing',     lambda : self.define_modePose('Posing'))
        menu_profile.addAction(self.icon_anim, 'ANIM', lambda   : self.define_modePose('ANIM'))

    def define_modePose(self, lbl):
        text_actual = self.btn_modePose.text()
        if not lbl == text_actual:
            # On set l'icone du menu
            vis_animOpt = False
            if lbl == 'Posing':
                wut().set_iconToBtn(self.btn_modePose, self.icon_pose)
            elif lbl == 'ANIM':
                wut().set_iconToBtn(self.btn_modePose, self.icon_anim)
                vis_animOpt = True
            self.parent.wid_anim.wid_toHide.setVisible(vis_animOpt)

            # On set le text du menu
            self.btn_modePose.setText(lbl)
            # On redefini le path
            cmdSPL().reload_andFilterPoses(self.parent)


