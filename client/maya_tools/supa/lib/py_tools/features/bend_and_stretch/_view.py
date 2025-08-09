from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout, QHBoxLayout, QSpinBox, QLabel

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.python.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget
from smks_core.src.qt.widgets.buttons.round_buttons import GreenButton
from maya_tools.supa.lib.py_tools.base_mvc_pattern.view import BaseMVCWidget

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class BendAndStretchMayaWidget(MayaWidget):
    ui_name = 'Bend & Stretch'
    icon_name = 'bend_dialog'

    bend_and_stretch_splits_changed = Signal(int)
    add_bend_and_stretch_clicked = Signal()

    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout()
        self._widget = BendAndStretchWidget()
        connect_child_signals_to_parent_signals(self._widget, self)
        main_layout.addWidget(self._widget)
        self.setLayout(main_layout)
        self._widget.add_bend_and_stretch_clicked.connect(self.test)

        self.setMinimumWidth(250)

    def test(self, *args, **kwargs):
        LOGGER.info(f'args: {args}')
        LOGGER.info(f'kwargs: {kwargs}')

    def set_splits_amount(self, amount: int):
        LOGGER.info(f'Setting splits amount: {amount}...')
        self._widget.set_splits_amount(amount)


class BendAndStretchWidget(BaseMVCWidget):
    bend_and_stretch_splits_changed = Signal(int)
    add_bend_and_stretch_clicked = Signal()
    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)


        self._splits_field = QSpinBox(parent=self)
        self._splits_field.valueChanged.connect(
                self.bend_and_stretch_splits_changed.emit)

        self._add_bend_and_stretch_btn = GreenButton(icon=SmartIcon('bend'),
                                                     text='Add Bend and '
                                                          'Stretch',
                                                     parent=self)
        self._add_bend_and_stretch_btn.setToolTip(
                'Add a Bend and Stretch system on selected base and tip '
                'joints.')
        self._add_bend_and_stretch_btn.clicked.connect(
                self.add_bend_and_stretch_clicked.emit)

        # layout.addLayout(splits_layout)
        options_layout = QHBoxLayout()
        options_layout.addStretch()
        options_layout.addWidget(QLabel('Splits'))
        options_layout.addWidget(self._splits_field)
        options_layout.addStretch()

        main_layout.addLayout(options_layout)
        main_layout.addWidget(self._add_bend_and_stretch_btn)

        main_layout.addStretch()

        self.setLayout(main_layout)

    def set_splits_amount(self, amount: int):
        LOGGER.info(f'Setting splits amount: {amount}...')
        self._splits_field.setValue(amount)
