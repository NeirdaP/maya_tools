from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton


class AssetStructureButtonsWidget(QWidget):
    select_and_apply_preset_clicked = Signal()
    add_child_limb_on_selected_clicked = Signal()
    mirror_asset_limbs_clicked = Signal()
    delete_asset_limbs_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        buttons = [
            ('preset', self.select_and_apply_preset_clicked,
             'Select and apply preset to asset'),
            ('add', self.add_child_limb_on_selected_clicked,
             'Add a child limb to selected limbs'),
            ('mirror_asset_limbs', self.mirror_asset_limbs_clicked,
             'Mirror all sided limbs that have to auto_mirror enabled'),
            ('delete', self.delete_asset_limbs_clicked,
             'Delete all asset limbs except for the root'),
        ]
        for icon, signal, tooltip in buttons:
            button = RoundButton(icon=icon, signal=signal)
            button.setToolTip(tooltip)
            main_layout.addWidget(button)

        main_layout.addStretch(1)

        self.setLayout(main_layout)
