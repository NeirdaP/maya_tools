from qtpy.QtWidgets import (QWidget, QVBoxLayout, QLineEdit, QListWidget,
                            QHBoxLayout, QLabel, QSizePolicy)
from qtpy.QtCore import Qt
from qtpy.QtGui import QPixmap

from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDialog
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon
from supa.resources import get_icon_path_from_name


class CastingListWidget(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)

    def set_all_select_state(self, state):
        for index in range(self.count()):
            item = self.item(index)
            item.setSelected(state)


class CastingDisplayDialog(MayaDialog):
    ui_name = 'casting_display_dialog'
    icon_name = 'casting_grey'

    def __init__(self):
        super().__init__()

        # self.setWindowTitle('Casting Display Dialog')
        # self.setWindowIcon(SmartIcon(self.icon_name))

        self.setLayout(QVBoxLayout())
        self.casting_display_widget = CastingDisplayWidget(self)
        self.layout().addWidget(self.casting_display_widget)
        self.setMinimumWidth(300)

    def set_controller(self, controller):
        self.casting_display_widget.set_controller(controller)


class CastingDisplayWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._controller = None

        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        icon_label = QLabel()
        icon_path = get_icon_path_from_name('filter')
        pixmap = QPixmap(icon_path)
        pixmap = pixmap.scaled(16, 16)
        icon_label.setPixmap(pixmap)

        filter_layout = QHBoxLayout()
        self.filter_field = QLineEdit()
        filter_tooltip = 'Filter characters by name'
        for widget in (self.filter_field, icon_label):
            widget.setToolTip(filter_tooltip)
            filter_layout.addWidget(widget)

        self.list_widget = CastingListWidget()

        self.count_label = QLabel()

        self.show_all_btn = SmartButton(icon=SmartIcon('light_on'),
                                        label=False)
        # self.select_all_btn.setIcon(SmartIcon('light_on'))
        self.hide_all_btn = SmartButton(icon=SmartIcon('light_off'),
                                        label=False)
        self.hide_all_btn.setIcon(SmartIcon('light_off'))
        footer_layout = QHBoxLayout()
        footer_layout.addWidget(self.count_label)
        footer_layout.addWidget(self.show_all_btn)
        footer_layout.addWidget(self.hide_all_btn)

        self.filter_field.textChanged.connect(self._set_filter)
        self.layout().addLayout(filter_layout)
        self.layout().addWidget(self.list_widget)
        self.layout().addLayout(footer_layout)


    @property
    def controller(self):
        return self._controller

    def _set_count(self, count):
        self.count_label.setText(f'{count} characters')

    def _set_filter(self, text):
        self.list_widget.clear()
        count = 0
        for character in self.controller.characters:
            if text in character:
                self.list_widget.addItem(character)
                count += 1

        self.list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        # width = (self.list_widget.sizeHintForColumn(0) + 2 *
        #          self.list_widget.frameWidth())
        # # self.list_widget.setFixedWidth(width)
        # self.list_widget.setMidLineWidth(width)
        self.list_widget.setSizePolicy(QSizePolicy.Expanding,
                                       QSizePolicy.Expanding)

        self._set_count(count)

    def _set_character(self, q_list_widget_item):
        if q_list_widget_item:
            character_name = q_list_widget_item.text()
            self.controller.display_asset_compounds(character_name)
        else:
            self.controller.set_all_compounds(True)

    def _show_all(self):
        """
        Display all characters
        Returns:

        """
        self.controller.set_all_compounds(True)
        self.list_widget.set_all_select_state(True)

    def _hide_all(self):
        """
        Hide all characters
        Returns:

        """
        self.controller.set_all_compounds(False)
        self.list_widget.set_all_select_state(False)

    def set_controller(self, controller):
        self._controller = controller

        self.filter_field.setText('')
        self._set_filter('')

        # self.list_widget.itemClicked.connect(self._item_clicked)
        self.list_widget.itemClicked.connect(self._set_character)
        self.show_all_btn.subscribe(self._show_all)
        self.show_all_btn.enable_icon()
        self.hide_all_btn.subscribe(self._hide_all)
        self.hide_all_btn.enable_icon()
