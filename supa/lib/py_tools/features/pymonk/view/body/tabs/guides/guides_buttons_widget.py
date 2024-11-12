from qtpy.QtWidgets import QHBoxLayout

from supa.lib.py_tools.features.pymonk.view.body.tabs._abstract_buttons_widget\
    import AbstractButtonsWidget
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class GuidesButtonsWidget(AbstractButtonsWidget):

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        lock_icon = SmartIcon('lock', color='orange')
        unlock_icon = SmartIcon('unlock', color='light green')

        self.export_guides_matrix_btn = self._get_button(self.export_icn)
        self.import_guides_matrix_btn = self._get_button(self.import_icn)
        self.export_guide_joints_shape_btn = self._get_button(self.export_icn)
        self.import_guide_joints_shape_btn = self._get_button(self.import_icn)
        self.print_guides_matrix_btn = self._get_button(self.print_icn)

        self.lock_guides_btn = self._get_button(lock_icon)
        self.unlock_guides_btn = self._get_button(unlock_icon)
        self.guides_mode_btn = SmartButton()

        lock_layout = QHBoxLayout()
        placement_layout = QHBoxLayout()
        shapes_layout = QHBoxLayout()

        lock_layout.addWidget(self.lock_guides_btn)
        lock_layout.addWidget(self.unlock_guides_btn)

        placement_layout.addWidget(self.export_guides_matrix_btn)
        placement_layout.addWidget(self.import_guides_matrix_btn)

        shapes_layout.addWidget(self.export_guide_joints_shape_btn)
        shapes_layout.addWidget(self.import_guide_joints_shape_btn)

        shapes_layout.addWidget(self.guides_mode_btn)

        grid_layout = self._add_grid_layout((('Lock', lock_layout),
                                              ('Placement', placement_layout),
                                              ('Shapes', shapes_layout)))

        self.layout().addLayout(grid_layout)

    def set_controller(self, ctrl):
        super().set_controller(ctrl)

        settings = {
            self.lock_guides_btn: ctrl.lock_selected_guides,
            self.unlock_guides_btn: ctrl.unlock_selected_guides,
            self.export_guides_matrix_btn: ctrl.export_guides_matrix,
            self.import_guides_matrix_btn: ctrl.import_guides_placement,
            self.export_guide_joints_shape_btn: ctrl.export_guide_joints_shape,
            self.import_guide_joints_shape_btn: ctrl.import_guide_joints_shape,
            self.print_guides_matrix_btn: ctrl.print_guides_matrix_dict,
            self.guides_mode_btn: ctrl.set_guides_mode,
        }
        for widget, callback in settings.items():
            widget.subscribe(callback)
