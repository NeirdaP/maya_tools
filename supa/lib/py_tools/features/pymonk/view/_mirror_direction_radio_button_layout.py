from qtpy.QtWidgets import QVBoxLayout, QRadioButton
from smks_core.logging import LOGGER

from smks_core.maya.rigging.pymonk.enums.pymonk_enum import PymonkEnum


class _MirrorDirectionRadioButtonLayout(QVBoxLayout):
    def __init__(self):
        super().__init__()
        self._controller = None

        for label, value in PymonkEnum.MIRROR_FROM_SIDE.items():
            radio_btn = QRadioButton(label)
            radio_btn.toggled.connect(self._on_radio_button_toggle)
            self.addWidget(radio_btn)
            if value == PymonkEnum.LEFT:
                self.left_to_right_btn = radio_btn

            elif value == PymonkEnum.RIGHT:
                self.right_to_left_btn = radio_btn
        self.left_to_right_btn.setChecked(True)

    def _on_radio_button_toggle(self):
        # Identify which radio button triggered the slot
        sender = self.sender()
        if sender.isChecked():
            print(f'{sender.text()} selected')
            side = PymonkEnum.MIRROR_FROM_SIDE.get(sender.text())
            LOGGER.info(f'side: {side}')
            self.controller.model.from_side = side
            LOGGER.info(f'self.controller.model.from_side: '
                        f'{self.controller.model.from_side}')

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller
