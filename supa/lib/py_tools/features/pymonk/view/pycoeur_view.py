import warnings

from supa.lib.py_tools.qt.smart_widgets import SmartIcon
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.view.headers import PycoeurHeader

from ._abstract_view_dialog import _AbstractViewDialog

from .asset_edit_view.asset_picker_widget import AssetPickerWidget

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PycoeurView(_AbstractViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyCoeur - Supamonks Python Animation Picker (beta)'

    def __init__(self, *args, **kwargs):
        super(PycoeurView, self).__init__(*args, **kwargs)
        self.setWindowIcon(SmartIcon('pycoeur'))

        self.header = PycoeurHeader()
        self.asset_edit_widget = AssetPickerWidget()

        self.buttons_layout.addStretch(1)
        for widget in (self.fit_view_button, self.refresh_button):
            self.buttons_layout.addWidget(widget)

        self.layout().addWidget(self.header)
        self.layout().addWidget(self.asset_edit_widget)
        self.layout().addLayout(self.buttons_layout)
