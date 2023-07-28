import warnings

from qtpy import QtWidgets
from qtpy import QtGui

from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from ._abstract_view_dialog import _AbstractViewDialog

from .asset_create_layout.asset_layout import PymonkAssetLayout
from .asset_edit_view.asset_edit_widget import AssetEditWidget

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PymonkView(_AbstractViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Auto rigging System (beta)'

    def __init__(self, *args, **kwargs):
        super(PymonkView, self).__init__(*args, **kwargs)
        self._controller = None
        self.menu = None

        self.setWindowIcon(sw.SmartIcon('pymonk_yellow'))

        self.asset_layout = PymonkAssetLayout()
        self.asset_edit_widget = AssetEditWidget()

        self.layout().addLayout(self.asset_layout)
        self.layout().addWidget(self.asset_edit_widget)
        self.layout().addLayout(self.buttons_layout)
        self.layout().addLayout(self.dev_layout)
