from qtpy import QtWidgets, QtCore, QtGui

from biomes.utils import utils
from biomes.ui.biomes_widgets import BaseConfirmDialog, BaseButton, TableWidget, NameItem

import smks_core.src.maya.pymel_scene._selection


class TableWithButtons(QtWidgets.QWidget):
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setLayout(QtWidgets.QVBoxLayout())
        self.table = Table(self)
        self.buttons = TableButtons(self)

        self.layout().addWidget(self.table)
        self.layout().addWidget(self.buttons)

        self.table.horizontalHeader().setSectionResizeMode(self.stretch_column_index(), QtWidgets.QHeaderView.Stretch)

    def get_selected_items(self):
        return self.table.get_selected_items()

    def stretch_column_index(self):
        return 0

    def remove(self):
        """
        Removes selected items
        """
        selected_items = self.get_selected_items()
        self._remove(selected_items)
        self.update_view()

    def add(self):
        """
        Add items
        """
        self._add()
        self.update_view()

    def update_view(self):
        self.table.clear()
        self.table.setRowCount(0)
        data = self._get_data()
        self.table.set_data(data)

    def remove_icon(self):
        """
        Implement this by returning the icon of the remove button
        :rtype: QtGui.QIcon
        :return: icon
        """
        return utils.get_icon("minus.png")

    def remove_dialogue_title(self):
        return "Remove"

    def add_icon(self):
        """
        Implement this by returning the icon of the remove button
        :rtype: QtGui.QIcon
        :return: icon
        """
        return utils.get_icon("plus.png")

    def add_tooltip(self):
        return "Add"

    def remove_tooltip(self):
        return "Remove"

    def row_items(self):
        """
        Override this by returning a list composed of QTableWidgetItem or QWidget
        This will define how many rows columns there is in the table
        First element of the list will be in the first row, second element in the second row, etc...
        :return: list of items composing a row
        :rtype: list
        """
        return [NameItem]

    def items_flags(self):
        """
        Override this by returning a list of itemFlags
        :rtype: list
        :return: list of flags
        """
        return [QtCore.Qt.ItemIsSelectable | QtCore.Qt.ItemIsEnabled]

    def _get_data(self):
        """
        Implement this by returning the data the ui has to display
        :return:
        """
        return []

    def _remove(self, names):
        """
        Implement this by updating the model and doing things necessary in the scene
        Called when ok of remove dialogue is clicked
        """
        raise NotImplementedError()

    def _add(self):
        """
        Implement this by updating the model and doing things necessary in the scene
        Called when add button is clicked
        """
        raise NotImplementedError()


class TableButtons(QtWidgets.QWidget):
    def __init__(self, widget, parent=None):
        super().__init__(parent)
        self.widget = widget
        self.setLayout(QtWidgets.QHBoxLayout())

        spacer = QtWidgets.QSpacerItem(50, 0, QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Minimum)
        self.remove_button = RemoveButton(self.widget)
        self.add_button = AddButton(self.widget)

        self.layout().addItem(spacer)
        self.layout().addWidget(self.remove_button)
        self.layout().addWidget(self.add_button)


class RemoveDialogue(BaseConfirmDialog):

    def __init__(self, widget, title, label, parent=None):
        super().__init__(title, label, parent)

        self.widget = widget

    def _on_ok_pressed(self):
        self.widget.remove()


class RemoveButton(BaseButton):
    def __init__(self, widget, parent=None):
        super().__init__(parent)
        self.widget = widget
        self.setIcon(self.widget.remove_icon())
        self.clicked.connect(self._show_remove__dialogue)
        self.setToolTip(self.widget.remove_tooltip())

    def _show_remove__dialogue(self):
        text = ", ".join(
            smks_core.src.maya.pymel_scene._selection.get_selected_items())
        RemoveDialogue(
            self.widget,
            self.widget.remove_dialogue_title(),
            "Remove <font color=yellow>{}</font>?".format(text),
            parent=self
        ).show()


class AddButton(BaseButton):
    def __init__(self, widget, parent=None):
        super().__init__(parent)
        self.widget = widget
        self.setIcon(self.widget.add_icon())
        self.clicked.connect(self.widget.add)
        self.setToolTip(self.widget.add_tooltip())


class DuplicateButton(BaseButton):
    def __init__(self, widget, parent=None):
        super().__init__(parent)
        self.widget = widget
        self.setIcon(self.widget.duplicate_icon())
        self.clicked.connect(self.widget.duplicate)
        self.setToolTip(self.widget.duplicate_tool_tip())


class Table(TableWidget):
    def __init__(self, widget, parent=None):
        super().__init__(len(widget.row_items()), parent)
        self.widget = widget
        self.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        self.horizontalHeader().hide()
        self.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectItems)

    def set_data(self, data):
        self.clear()
        for row_data in data:
            self._add(row_data)

    def get_selected_items(self):
        return [item.text() for item in self.selectedItems()]

    def _add(self, row_data):
        """
        Adds a row with given name
        Only affects view
        :param name: name of item to add
        :return: row index of added item
        :rtype: int
        """
        row = self.rowCount()
        self.insertRow(row)
        for column, item in enumerate(self.widget.row_items()):
            if issubclass(item, QtWidgets.QTableWidgetItem):
                name_item = item(self.widget.controller, self.widget.main_window, row_data[column])
                try:
                    name_item.setFlags(self.widget.items_flags()[column])
                except IndexError:
                    pass

                self.setItem(row, column, name_item)

            elif issubclass(item, QtWidgets.QWidget):
                self.setCellWidget(
                    row,
                    column,
                    item(self.widget.controller, self.widget.main_window, row_data[column], parent=self))

        return row

