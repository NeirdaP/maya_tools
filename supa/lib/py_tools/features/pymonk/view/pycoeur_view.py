import warnings

from qtpy import QtWidgets
from qtpy import QtGui

from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from ._abstract_view_dialog import _AbstractViewDialog

from .asset_create_layout.asset_layout import PycoeurAssetLayout
from .asset_edit_view.asset_picker_widget import AssetPickerWidget

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PycoeurView(_AbstractViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyCoeur - Supamonks Python Animation Picker (beta)'

    def __init__(self, *args, **kwargs):
        super(PycoeurView, self).__init__(*args, **kwargs)
        self.setWindowIcon(sw.SmartIcon('pycoeur'))

        self.asset_layout = PycoeurAssetLayout()
        self.asset_edit_widget = AssetPickerWidget()

        self.layout().addLayout(self.asset_layout)
        self.layout().addWidget(self.asset_edit_widget)
        self.layout().addLayout(self.buttons_layout)
        self.layout().addLayout(self.dev_layout)
