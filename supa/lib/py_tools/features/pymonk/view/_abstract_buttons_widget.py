from qtpy.QtWidgets import (QWidget, QVBoxLayout, QGridLayout, QLayout,
                            QGroupBox, QHBoxLayout)

from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class AbstractButtonsWidget(QWidget):
    tab_label = 'Guides'

    @staticmethod
    def _get_button(icon):
        kwargs = {'label': False}
        return SmartButton(icon=icon, **kwargs)

    @staticmethod
    def _get_icon(icon_name):
        return SmartIcon(icon_name, color='yellow')

    @staticmethod
    def _add_grid_layout(widgets_list):
        grid_layout = QGridLayout()

        row = 0
        for col, (text, item) in enumerate(widgets_list):
            assert isinstance(text, str)
            assert isinstance(item, (QLayout, QWidget))
            stretch = 0
            widget = QGroupBox(text)
            layout = QHBoxLayout()
            layout.setContentsMargins(2, 2, 2, 2)
            widget.setLayout(layout)
            if isinstance(item, QWidget):
                layout.addWidget(item)
            elif isinstance(item, QLayout):
                layout.addLayout(item)
            grid_layout.addWidget(widget, 0, col)
            grid_layout.setColumnStretch(col, stretch)
        # grid_layout.addWidget(QLabel(''), 0, col)

        # add a last column with a stretch
        last_column = col + 1
        grid_layout.addWidget(QWidget(), row, last_column)
        grid_layout.setColumnStretch(last_column, 1)

        return grid_layout

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._controller = None
        self.graph = None
        self.buttons_widget = None

        self.export_icn = SmartIcon('save', color='yellow')
        self.import_icn = SmartIcon('load', color='yellow')
        self.print_icn = SmartIcon('print')
        self.preset_icon = SmartIcon('preset')

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        self.setLayout(layout)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    def set_controller(self, controller):
        self._controller = controller
