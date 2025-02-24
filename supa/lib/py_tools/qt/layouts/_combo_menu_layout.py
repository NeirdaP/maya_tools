"""Combo Menu Layouts."""
from typing import Callable, Any

from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QVBoxLayout, QHBoxLayout, QMenuBar, QLabel,
                            QLineEdit, QAction)

from smks_core.src.logging import LOGGER, get_
from smks_core.src.python.object_types import check_type

from supa.lib.py_tools.qt.widgets.buttons.icon_button import IconWidget
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class ComboMenuLayout(QVBoxLayout):
    _data_type = None
    _menu_name = None
    _tooltip = None

    def __init__(self, label=False):
        super().__init__()
        self._controller = None
        self._setter = None

        self.setSpacing(0)
        menu_layout = QHBoxLayout()
        menu_bar = QMenuBar()

        self.menu = menu_bar.addMenu(self.menu_name)
        if self.tooltip:
            menu_bar.setToolTip(self.tooltip)
        self.menu.triggered.connect(self._set_action)
        menu_layout.addStretch()
        menu_layout.addWidget(menu_bar)
        menu_layout.addStretch()

        label_layout = QHBoxLayout()

        self.use_label = False
        if self.use_label:
            self.icon_widget = QLabel()
            self.icon_widget.setAlignment(Qt.AlignCenter)
        else:
            self.icon_widget = IconWidget()
            self.icon_widget.isFlat()
        self.label = QLineEdit()
        self.label.setReadOnly(True)
        label_layout.addWidget(self.icon_widget)
        if label:
            label_layout.addWidget(self.label)
            label_layout.addStretch()

        self.addLayout(menu_layout)
        self.addLayout(label_layout)
        self.addStretch()

        self._disable_widgets = (self.menu, self.label, self.icon_widget)

        self._items = []
        self._index = 0
        self._external_callbacks = []

    # region Properties
    @property
    def controller(self):
        if not self._controller:
            raise NotImplementedError(f'Please define a controller for '
                                      f'{self.__class__.__name__}')
        return self._controller

    @property
    def data_type(self):
        if not self._data_type:
            raise NotImplementedError(f'Please define a data_type for '
                                      f'{self.__class__.__name__}')
        return self._data_type

    @property
    def menu_name(self) -> str:
        if not self._menu_name:
            raise NotImplementedError(f'Please define a data_type for '
                                      f'{self.__class__.__name__}')
        return self._menu_name

    @property
    def tooltip(self) -> str:
        if not self._tooltip:
            raise NotImplementedError(f'Please define a data_type for '
                                      f'{self.__class__.__name__}')
        return self._tooltip

    @property
    def setter(self):
        if not self._setter:
            raise NotImplementedError(f'Please define  a setter for '
                                      f'{self.__class__.__name__}')
        return self._setter

    @property
    def items(self):
        return self._items

    @property
    def index(self):
        return self._index
    # endregion

    # region Static Methods
    @staticmethod
    def _get_icon_from_item(item: str):
        check_type(item, str, 'item')
        icon_name = item
        if icon_name.startswith('-'):
            icon_name = f'minus_{icon_name[1:]}'
        return SmartIcon(icon_name)
    # endregion

    # region Public Methods
    def initialize(self, index=None):
        if not self.items:
            return None
        index = 0 if index is None else index
        LOGGER.debug(f'Initializing {__name__}...')

        value = self.get()
        LOGGER.debug(f'{get_(2)}Returning value: {value}')
        return value

    def set_index(self, index):
        LOGGER.debug(f'{get_(1)}Setting current index to: {index}')
        self._set_action(self.menu.actions()[index])

    # def get_index(self):
    #     LOGGER.info('self.index: {}'.format(self.index))
    #     return self.index

    def set_items(self):
        items = [str(_) for _ in self.items]
        for item in items:
            self.menu.addAction(self._get_icon_from_item(item), item)

    def set_value(self, value: Any):
        for i, action in enumerate(self.menu.actions()):
            if action.text() == 'none':
                if value is None:
                    self._set_action(action)
                    return
                continue

            # cast into Enum instance
            transform_type = self.data_type(action.text())
            if value is transform_type:
                self._set_action(action)
                return

        raise ValueError('Unable to find any action with a text matching '
                         f'value: {value}')

    def get(self):
        value = self.label.text()
        return_value = None if value == 'none' else value
        LOGGER.debug(f'return_value: {return_value} (type: '
                     f'{type(return_value)})')
        return return_value

    def set_widgets_enabled(self, state):
        for widget in self._disable_widgets:
            widget.setEnabled(state)

    def subscribe(self, callback: Callable):
        """
        Observer pattern allowing distant function to be passed through the
        callback parameter and executed on QMenu.triggered signal.
        Args:
            callback: callback function to be executed
        """
        if callback in self._external_callbacks:
            LOGGER.warning(f'callback {callback} has already subscribed to '
                           f'{self}')
        else:
            LOGGER.info(f'callback {callback} successfully subscribed to '
                        f'{self}')
            self._external_callbacks.append(callback)
    # endregion

    # region Private Methods
    def _set_action(self, q_action: QAction):
        """
        Sets all at once the index, label and label icon based on
        passed parameter q_action.
        When subclassing, please make sure to execute _run_external_callbacks
        method after running this inherited method.
        Args:
            q_action: q_action passed as a connected signal
        """
        LOGGER.debug(f'q_action: {q_action}')
        self._index = self.menu.actions().index(q_action)
        LOGGER.info(f'self.index: {self.index}')

        self.label.setText(q_action.text())

        self.icon_widget.setToolTip(q_action.text())
        if self.use_label:
            self.icon_widget.setPixmap(q_action.icon().pixmap(24, 24))
        else:
            self.icon_widget.setIcon(q_action.icon())

    def _run_external_callbacks(self):
        if self._external_callbacks:
            LOGGER.info('Running external callback...')
            for callback in self._external_callbacks:
                LOGGER.info(f'{get_(1)}- {callback}')
                callback()
    # endregion
