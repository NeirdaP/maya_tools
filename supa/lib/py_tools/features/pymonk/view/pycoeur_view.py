import warnings

from qtpy.QtWidgets import QLabel

from supa.lib.py_tools.qt.smart_widgets import SmartIcon
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.view._headers import PycoeurHeader

from ._abstract_view_dialog import _AbstractViewDialog

from supa.lib.py_tools.features.pymonk.view.body.asset_picker_widget \
    import AssetPickerWidget
from .body.lod_slider import LodSlider

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PycoeurView(_AbstractViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyCoeur - Supamonks Python Animation Picker (beta)'
    keep_unique = False

    def __init__(self, *args, **kwargs):
        super(PycoeurView, self).__init__(*args, **kwargs)
        self.setWindowIcon(SmartIcon('pycoeur'))

        self.header = PycoeurHeader()
        self.asset_edit_widget = AssetPickerWidget()

        visibility_icon = SmartIcon('display')

        label = QLabel()
        pixmap = visibility_icon.pixmap(24, 24)
        label.setPixmap(pixmap)

        self.lod_slider = LodSlider()

        self.buttons_layout.addWidget(label)
        self.buttons_layout.addWidget(self.lod_slider)
        self.buttons_layout.addStretch(1)
        for widget in (self.fit_view_button, self.refresh_button):
            self.buttons_layout.addWidget(widget)

        self.layout().addWidget(self.header)
        self.layout().addWidget(self.asset_edit_widget)
        self.layout().addLayout(self.buttons_layout)

    def set_controller(self, controller):
        super(PycoeurView, self).set_controller(controller)
        self.lod_slider.valueChanged.connect(self.controller.
                                             set_level_of_detail)
