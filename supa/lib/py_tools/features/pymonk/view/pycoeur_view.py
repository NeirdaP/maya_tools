import warnings

from qtpy.QtWidgets import QLabel, QCheckBox, QHBoxLayout

from supa.lib.py_tools.qt.smart_widgets import SmartIcon, SmartButton
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.view._headers import PycoeurHeader
from ._abstract_graph_view_dialog import _AbstractGraphViewDialog

from supa.lib.py_tools.features.pymonk.view.body.asset_picker_widget \
    import AssetPickerWidget
from .body.lod_slider import LodSlider

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PycoeurView(_AbstractGraphViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'pycoeur_view'
    keep_unique = True
    icon_name = 'pycoeur'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.setWindowIcon(SmartIcon('pycoeur'))

        self.header = PycoeurHeader()
        self.asset_edit_widget = AssetPickerWidget()

        visibility_icon = SmartIcon('display')

        label = QLabel()
        pixmap = visibility_icon.pixmap(24, 24)
        label.setPixmap(pixmap)

        self.hierarchy_check_box = QCheckBox('Hierarchy')
        self.hierarchy_check_box.setChecked(True)

        self.footer_layout.addWidget(label)
        self.footer_layout.addWidget(self.lod_slider)
        self.footer_layout.addStretch(1)
        self.footer_layout.addWidget(self.hierarchy_check_box)
        self.footer_layout.addStretch(1)
        for widget in (self.fit_view_button, self.refresh_button):
            self.footer_layout.addWidget(widget)

        buttons_layout = QHBoxLayout()
        self.select_all_btn = SmartButton()
        self.flip_selected_btn = SmartButton()
        self.mirror_selected_btn = SmartButton()
        self.reset_selected_btn = SmartButton()
        buttons_layout.addWidget(self.select_all_btn)
        buttons_layout.addWidget(self.flip_selected_btn)
        buttons_layout.addLayout(self.mirror_direction_radio_button_layout)
        buttons_layout.addWidget(self.mirror_selected_btn)
        buttons_layout.addWidget(self.reset_selected_btn)

        self.layout().addWidget(self.header)
        self.layout().addWidget(self.asset_edit_widget)
        self.layout().addLayout(buttons_layout)
        self.layout().addLayout(self.footer_layout)

    def set_edges_display(self, state):
        self.current_graph.set_edges_display(state)

    def set_controller(self, controller):
        super().set_controller(controller)

        self.mirror_direction_radio_button_layout.set_controller(controller)

        self.lod_slider.valueChanged.connect(self.controller.
                                             set_level_of_detail)
        self.hierarchy_check_box.stateChanged.connect(self.set_edges_display)
        self.select_all_btn.subscribe(controller.select_all)
        self.flip_selected_btn.subscribe(controller.flip_selected)
        self.mirror_selected_btn.subscribe(controller.mirror_selected)
        self.reset_selected_btn.subscribe(controller.reset_selected)

