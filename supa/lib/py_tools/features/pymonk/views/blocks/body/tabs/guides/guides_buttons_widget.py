from qtpy.QtWidgets import QHBoxLayout

from supa.lib.py_tools.features.pymonk.view._abstract_buttons_widget import AbstractButtonsWidget
from supa.lib.py_tools.qt.layouts.utils import add_grid_layout
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class GuidesButtonsWidget(AbstractButtonsWidget):


    def __init__(self, parent=None):
        super().__init__(parent=parent)

        lock_icon = SmartIcon('lock', color='orange')
        unlock_icon = SmartIcon('unlock', color='light green')

        self.print_guides_matrix_btn = self._get_button(self.print_icn)

        self.lock_guides_btn = self._get_button(lock_icon)
        self.unlock_guides_btn = self._get_button(unlock_icon)

        lock_layout = QHBoxLayout()

        lock_layout.addWidget(self.lock_guides_btn)
        lock_layout.addWidget(self.unlock_guides_btn)

        print_layout = QHBoxLayout()
        print_layout.addWidget(self.print_guides_matrix_btn)

        grid_layout = add_grid_layout([('Lock', lock_layout),
                                       ('Print', print_layout)])
        self.layout().addLayout(grid_layout)

    def set_controller(self, ctrl):
        """TODO - Restore properly with Signal"""
        super().set_controller(ctrl)

        settings = {
            self.lock_guides_btn: ctrl.lock_selected_guides,
            self.unlock_guides_btn: ctrl.unlock_selected_guides,
            self.print_guides_matrix_btn: ctrl.print_guides_matrix_dict,
        }
        for widget, callback in settings.items():
            widget.subscribe(callback)
