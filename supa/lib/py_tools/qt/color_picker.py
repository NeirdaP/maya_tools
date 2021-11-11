"""Color Picker Module."""
from smks_core.utils.python import logging_tools
from qtpy import QtWidgets, QtCore, QtGui
from smks_core.utils.maya import display, lib, selection

LOGGER = logging_tools.get_smks_core_logger()


class ColorPicker(QtWidgets.QTableWidget):
    """Color Picker Class."""

    def __init__(self, colors=list(lib.MAYA_COLORS), max_row=3, parent=None):
        """Constructor."""
        super(ColorPicker, self).__init__(parent=parent)

        self.colors = colors
        max_col = len(self.colors) / max_row
        LOGGER.debug('max col = {} max row = {}'.format(max_col, max_row))

        self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)

        self.setRowCount(max_row)
        self.setColumnCount(max_col)

        h_header = self.horizontalHeader()
        v_header = self.verticalHeader()
        h_header.hide()
        v_header.hide()

        ICON_WIDTH = 32
        ICON_HEIGHT = 16

        col = 0
        row = 0
        self.item_dict = {}
        for i, (color_name, rgb_code) in enumerate(colors):
            q_color = QtGui.QColor(
                rgb_code[0] * 255,
                rgb_code[1] * 255,
                rgb_code[2] * 255)

            item = QtWidgets.QTableWidgetItem()
            col = i / 3
            row = i % 3
            self.setItem(row, col, item)

            brush = QtGui.QBrush(q_color)
            item.setBackground(brush)
            self.item_dict[color_name] = item

        total_width = self.columnCount() * ICON_WIDTH
        total_height = self.rowCount() * ICON_HEIGHT
        LOGGER.debug(
            'specified size = {} x {}'.format(total_width, total_height))

        self.setContentsMargins(0, 0, 0, 0)
        self.setFixedSize(QtCore.QSize(total_width, total_height))
        self.setSelectionMode(
            QtWidgets.QAbstractItemView.SelectionMode.NoSelection)
        self.setStyleSheet('QTableWidget { border: 0;}')
        self.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        for c in range(self.columnCount()):
            self.setColumnWidth(c, ICON_WIDTH)
        for r in range(self.rowCount()):
            self.setRowHeight(r, ICON_HEIGHT)

        self.itemClicked.connect(self._set_item_color)

    def _set_item_color(self, item):
        """Set Item Color."""
        LOGGER.debug('item: {}'.format(item))
        selected_items = selection.get_selected_items()
        for color_name, table_item in self.item_dict.iteritems():
            if item is table_item:
                self.color = color_name
        LOGGER.debug('self.color: {}'.format(self.color))
        LOGGER.debug(self.color)

        if selected_items:
            for item in selected_items:
                display.set_color(item, self.color)
            LOGGER.debug(
                "Succesfully set '{}' color on {} selected items.".format(
                    self.color, len(selected_items)))
