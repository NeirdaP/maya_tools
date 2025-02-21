"""Combo Menu Layouts."""
from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QVBoxLayout, QHBoxLayout, QMenuBar, QLabel,
                            QLineEdit)

from smks_core.src.logging import LOGGER, SPACE

from supa.lib.py_tools.qt.widgets.buttons.icon_button import IconWidget
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class ComboMenuLayout(QVBoxLayout):
    @staticmethod
    def get_icon(_type):
        return SmartIcon(_type)

    def __init__(self, menu_name, tooltip='', label=False):
        super().__init__()
        self._controller = None
        self.setSpacing(0)
        menu_layout = QHBoxLayout()
        self.menu_bar = QMenuBar()
        self.menu = self.menu_bar.addMenu(menu_name)
        if tooltip:
            self.menu_bar.setToolTip(tooltip)
        self.menu.triggered.connect(self._set_action)
        menu_layout.addStretch()
        menu_layout.addWidget(self.menu_bar)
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

    @property
    def controller(self):
        return self._controller

    @property
    def items(self):
        return self._items

    @property
    def index(self):
        return self._index

    def _set_action(self, q_action):
        """
        Sets all at once the index, label and label icon based on
        passed parameter q_action.
        When subclassing, please make sure to execute _run_external_callbacks
        method after running this inherited method.
        :param q_action: q_action passed as a connected signal
        :type q_action: QAction
         """
        LOGGER.debug('q_action: {}'.format(q_action))
        self._index = self.menu.actions().index(q_action)
        LOGGER.info('self.index: {}'.format(self.index))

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
                LOGGER.info('{}- {}'.format(SPACE, callback))
                callback()

    def initialize(self, index=None):
        if not self.items:
            return None
        index = 0 if index is None else index
        LOGGER.debug('Initializing {}...'.format(__name__))

        value = self.get()
        LOGGER.debug('{}Returning value: {}'.format(SPACE * 2, value))
        return value

    def set_index(self, index):
        LOGGER.debug('{}Setting current index to: {}'.format(SPACE, index))
        self._set_action(self.menu.actions()[index])

    # def get_index(self):
    #     LOGGER.info('self.index: {}'.format(self.index))
    #     return self.index

    def set_items(self):
        items = list(self.items)
        for item in items:
            self.menu.addAction(self.get_icon(str(item)), str(item))

    def set_value(self, value):
        for i, action in enumerate(self.menu.actions()):
            LOGGER.info('action.text(): {}'.format(action.text()))
            if str(value) == action.text():
                LOGGER.info(
                    'Setting action number {} from matching value {}'.format(
                        i, value))
                self._set_action(action)
                return
            elif value is None and action.text() == 'none':
                LOGGER.info(
                    'Setting action number {} from matching value {}'.format(
                        i, value))
                self._set_action(action)
                return
        raise ValueError('Unable to find any action with a text matching '
                         'value: {}'.format(value))

    def get(self):
        value = self.label.text()
        return_value = None if value == 'none' else value
        LOGGER.debug('return_value: {} (type: {})'.format(
            return_value, type(return_value)))
        return return_value

    def set_widgets_enabled(self, state):
        for widget in self._disable_widgets:
            widget.setEnabled(state)

    def subscribe(self, callback):
        """
        Observer pattern allowing distant function to be passed through the
        callback parameter and executed on QMenu.triggered signal.
        :param callback: callback function to be executed
        :type callback: function
        """
        if callback in self._external_callbacks:
            LOGGER.warning('callback {} has already subscribed to {}'.format(
                callback, self))
        else:
            LOGGER.info('callback {} successfully subscribed to {}'.format(
                callback, self))
            self._external_callbacks.append(callback)
