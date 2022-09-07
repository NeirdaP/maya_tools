from qtpy import QtCore, QtGui, QtWidgets

from ...spl_utilities_lib.spl_windowUtilities import spl_windowUt as wut

from .spl_mainMenuBar       import spl_mainMenuBar       as menuBar
from .spl_charWidget        import spl_charWidget        as proj
from .spl_widAllPoses       import spl_widAllPoses       as wPoses
from .spl_researchWidget    import spl_researchWidget    as search
from .spl_animOptionsWidget import spl_animOptionsWidget as animWid


class spl_mainWidget(QtWidgets.QWidget):
    def __init__(self, parent):
        self.parent       = parent
        super(spl_mainWidget, self).__init__(self.parent)
        ###############################
        # Main layout
        self.size_wh      = self.parent.size()
        self.layout_main  = wut().create_QVBLayoutTop(self, self.size_wh.width(), 10)
        self.layout_main.setContentsMargins(0,2,0,0)
        # Storage
        self.menuBar      = menuBar(self)
        self.wid_project  = proj(self)
        self.wid_scroll   = wPoses(self)
        self.scroll = wut().set_scrollWid(self.wid_scroll)
        self.scroll.setMinimumHeight(150)
        self.wid_search   = search(self)
        self.wid_anim     = animWid(self)
        sep = QtWidgets.QFrame()
        sep.setFrameShape(QtWidgets.QFrame.HLine)

        self.menuBar.create_widget()

        self.wid_project.create_widget()
        self.wid_scroll.create_widget()
        # Sorting widgets
        self.layout_main.addWidget(self.menuBar)
        self.layout_main.addWidget(self.wid_project)
        self.layout_main.addWidget(sep)
        self.layout_main.addWidget(self.wid_anim)
        self.layout_main.addWidget(self.scroll)
        self.layout_main.addWidget(self.wid_search)
