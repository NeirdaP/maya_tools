from qtpy import QtCore, QtGui

from maya_tools.src.lib.py_tools.spl import spl_windowUtilities
from maya_tools.src.lib.py_tools.spl import parameters
from maya_tools.src.lib.py_tools.spl import spl_commands
import supa.lib.py_tools.debug_lib as dg

# from spl_window.spl_utilities_lib.spl_windowUtilities \
# import spl_windowUt as wut
# from spl_window.spl_utilities_lib.parameters \
# import parameters as var
# from spl_window.spl_commands_lib.spl_commands \
# import spl_commands as cmdSPL


class SplMainMenuBar(QtWidgets.QWidget):
    def __init__(
            self,
            main_widget=None,
            anim_options_widget=None):
        super(SplMainMenuBar, self).__init__(None)

        self.debug = 1

        self.main_widget = main_widget
        self.anim_options_widget = anim_options_widget

        self.wut = spl_windowUtilities.SplWindowUt()
        self.var = parameters.Parameters()
        # self.cmdSPL = spl_commands.SplCommands()

        self.size_wh = self.main_widget.size()
        self.layout_main = self.wut.create_QHBLayoutTop(
            self, self.size_wh.width())
        # path_icon = self.var.get_default_icon_file_path()

        # Widget
        self.mode_button = self.wut.create_toolButton('', 100, 25)
        reload_button_icon_path = self.var.get_reload_icon_file_path()
        self.reload_button = self.wut.create_toolIconButton(
            'R', 25, 25, reload_button_icon_path)
        # self.reload_button = self.wut.create_toolIconButton(
        #     'R', 25, 25, path_icon +
        #     '/animUI_icons/mainUtilities_icons/animUI_mu_reload_pic.png')

        # path_iconFolder = self.var.get_ui_preset_path()
        anim_icon_file_path = self.var.get_anim_icon_file_path()
        posing_icon_file_path = self.var.get_posing_icon_file_path()
        self.anim_icon = QtGui.QIcon()
        self.anim_icon.addPixmap(
            QtGui.QPixmap(anim_icon_file_path))
        self.pose_icon = QtGui.QIcon()
        self.pose_icon.addPixmap(
            QtGui.QPixmap(posing_icon_file_path))

        self.default_mode = 'Posing'
        self.default_mode_action = None
        self.mode_button.setToolButtonStyle(
            QtCore.Qt.ToolButtonTextBesideIcon)

        self.layout_main.addWidget(self.mode_button, 0, QtCore.Qt.AlignLeft)
        self.layout_main.addWidget(self.reload_button, 1, QtCore.Qt.AlignLeft)

    def reload_saved_items(self):
        debug = self.debug
        LOGGER.info(2, debug, "reload_saved_items()...")
        spl_commands.SplCommands().reload_andFilterPoses(self.main_widget)

    def create_mode_menu(self):
        mode_menu = QtGui.QMenu()
        self.mode_button.setMenu(mode_menu)
        self.mode_button.setPopupMode(QtGui.QToolButton.InstantPopup)
        # icons = self.icons
        modes = {
            'Posing': self.pose_icon,
            'Anim': self.anim_icon
        }
        for mode_name, icon in modes.items():
            action = mode_menu.addAction(icon, mode_name)
            if mode_name == self.default_mode:
                self.default_mode_action = action

        mode_menu.triggered.connect(self.update_mode)

    def init(self):
        self.mode_button.menu().setActiveAction(self.default_mode_action)
        # self.set_mode(self.default_mode)
        print('default action activated')

    def set_mode(self, new_mode):
        debug = self.debug
        LOGGER.info(2, debug, "set_mode({})...".format(new_mode))
        mode_button = self.mode_button

        current_mode = mode_button.text()
        if new_mode != current_mode:
            # On set l'icone du menu
            vis_animOpt = False
            if new_mode == 'Posing':
                self.wut.set_iconToBtn(self.mode_button, self.pose_icon)
            elif new_mode == 'Anim':
                self.wut.set_iconToBtn(self.mode_button, self.anim_icon)
                vis_animOpt = True
            # self.anim_options_widget.wid_toHide.setVisible(vis_animOpt)
            # it is done by SplAnimOptionsWidget now

            # On set le text du menu
            self.mode_button.setText(new_mode)

            # On redefini le path
            spl_commands.SplCommands().reload_andFilterPoses(self.main_widget)

    def update_mode(self, action):
        print('action: {}'.format(action))
        new_mode = action.text()
        print('new_mode: {}'.format(new_mode))
        self.set_mode(new_mode)

    def create_widget(self):
        self.create_mode_menu()
        self.set_mode(self.default_mode)

        self.reload_button.clicked.connect(self.reload_saved_items)

