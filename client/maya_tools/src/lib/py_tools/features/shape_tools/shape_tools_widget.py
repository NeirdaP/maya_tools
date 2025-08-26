from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.python.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.blocks.curve_script_widget import CurveScriptWidget
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog

from smks_core.src.qt.dialogs.maya_widget import MayaWidget
from smks_core.src.user_utils import get_name_from_user
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class ShapeToolsWidget(MayaWidget):
    ui_name = 'Shape_Tools_Dialog'
    icon_name = 'shapes'

    select_ghost_shapes_clicked = Signal()

    # CurveScriptWidget
    script_selected_curve_clicked = Signal()
    store_curve_script_clicked = Signal()
    create_curve_from_script_clicked = Signal()

    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout()

        self._curve_script_widget = CurveScriptWidget(parent=self)
        connect_child_signals_to_parent_signals(self._curve_script_widget,
                                                self)

        select_ghost_shapes_button = SmartButton(icon='ghost', parent=self)
        select_ghost_shapes_button.clicked.connect(
                self.select_ghost_shapes_clicked)

        main_layout.addWidget(self._curve_script_widget)
        main_layout.addWidget(select_ghost_shapes_button)
        main_layout.addStretch(1)

        self.setLayout(main_layout)

    def update_curve_scripts_line(self, text: str):
        self._curve_script_widget.update_curve_scripts_line(text)

    def get_name_from_user(self, prefilled: str=None):
        return get_name_from_user(prefilled, parent=self)

    def confirm_override(self, exception: Exception=None):
        override_dialog = RoundedConfirmDialog(f'{exception}.'
                                               f'Do you want to override it?',
                                               parent=self)
        return override_dialog.exec_()
