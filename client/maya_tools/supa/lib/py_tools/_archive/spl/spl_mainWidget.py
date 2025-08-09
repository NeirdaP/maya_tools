from qtpy import QtGui, QtWidgets
from maya_tools.supa.lib.py_tools.spl import spl_windowUtilities
from maya_tools.supa.lib.py_tools.spl import spl_mainMenuBar
from maya_tools.supa.lib.py_tools.spl import spl_charWidget
from maya_tools.supa.lib.py_tools.spl import spl_saved_items_widget
from maya_tools.supa.lib.py_tools.spl import spl_researchWidget
from maya_tools.supa.lib.py_tools.spl import spl_animOptionsWidget
import supa.lib.py_tools.debug_lib as dg

# reload(spl_windowUtilities)
# reload(spl_mainMenuBar)
# reload(spl_charWidget)
# reload(spl_saved_items_widget)
# reload(spl_researchWidget)
# reload(spl_animOptionsWidget)
# reload(dg)

# from spl_window.spl_utilities_lib.spl_windowUtilities \
# import spl_windowUt as wut
# from spl_mainMenuBar       import spl_mainMenuBar       as menuBar
# from spl_charWidget        import spl_charWidget        as proj
# from spl_widAllPoses       import spl_widAllPoses       as wPoses
# from spl_researchWidget    import spl_researchWidget    as search
# from spl_animOptionsWidget import spl_animOptionsWidget as animWid


class SplMainWidget(QtWidgets.QWidget):
    def __init__(self, parent):
        super(SplMainWidget, self).__init__(parent)

        # Attributes
        self.debug = 1
        self.main_dialog = parent
        self.size_wh = self.main_dialog.size()
        self.wut = spl_windowUtilities.SplWindowUt()

        dg.dPrint(2, self.debug, "SplMainWidget({})...".format(parent))

        # Main layout
        self.main_layout = self.wut.create_QVBLayoutTop(
            self, self.size_wh.width(), 10)
        self.main_layout.setContentsMargins(0, 2, 0, 0)

        # Storage
        self.anim_options_widget = spl_animOptionsWidget.SplAnimOptionsWidget(
            self)
        print('self.anim_options_widget: {}'.format(self.anim_options_widget))

        self.char_widget = spl_charWidget.SplCharWidget(self)

        self.wid_scroll = spl_saved_items_widget.SavedItemsWidget(self)
        self.scroll = self.wut.set_scrollWid(self.wid_scroll)
        self.scroll.setMinimumHeight(150)

        self.wid_search = spl_researchWidget.SplResearchWidget(self)
        sep = QtWidgets.QFrame()
        sep.setFrameShape(QtWidgets.QFrame.HLine)

        self.menuBar = spl_mainMenuBar.SplMainMenuBar(
            main_widget=self,
            anim_options_widget=self.anim_options_widget)

        self.menuBar.create_widget()
        self.wid_scroll.create_widget()
        self.char_widget.create_widget()

        # Sorting widgets
        self.main_layout.addWidget(self.menuBar)
        self.main_layout.addWidget(self.char_widget)
        self.main_layout.addWidget(sep)
        self.main_layout.addWidget(self.anim_options_widget)
        self.main_layout.addWidget(self.scroll)
        self.main_layout.addWidget(self.wid_search)

        # connect everything together
        self.menuBar.mode_button.menu().triggered.connect(
            self.handle_mode_button_menu_triggered)

        # set default state of the application
        self.menuBar.init()
        self.anim_options_widget.set_mode(
            self.menuBar.mode_button.menu().activeAction().text())

    def get_selected_user(self):
        return self.char_widget.get_selected_user()

    def get_selected_project(self):
        return self.char_widget.get_selected_project()

    def get_selected_asset(self):
        return self.char_widget.get_selected_asset()

    def handle_mode_button_menu_triggered(self, action):
        print('handle_mode_button_menu_triggered %s' % action.text())
        self.anim_options_widget.set_mode(action.text())
