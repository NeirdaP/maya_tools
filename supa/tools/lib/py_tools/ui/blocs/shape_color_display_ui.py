import logging
from qtpy import QtGui, QtWidgets, QtCore, QtWidgets
from supa.tools.lib.py_tools.maya import display, shapes, selection

reload(display)
reload(shapes)
reload(selection)


class ShapeColorDisplayUi(QtWidgets.QGroupBox):
    def __init__(
            self, title='Shapes Color Display', model=None,
            parent=None):

        super(ShapeColorDisplayUi, self).__init__(title, parent=parent)

        self.model = model

        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        colors = display.supa_colors()
        colors_amount = len(colors)
        logger.debug('Found {} colors'.format(colors_amount))
        max_row = 3
        max_col = colors_amount / max_row
        logger.debug('max col = {} max row = {}'.format(max_col, max_row))

        # Qt -----------------------------------------------------------------
        intermediate_layout = QtWidgets.QVBoxLayout()
        self.setLayout(intermediate_layout)

        self.visibility_widget = QtWidgets.QWidget()
        intermediate_layout.addWidget(self.visibility_widget)

        set_members_display_layout = QtWidgets.QVBoxLayout()
        self.visibility_widget.setLayout(set_members_display_layout)

        # QTableWidget --------------------------------------------------------
        table = QtWidgets.QTableWidget()

        h_header = table.horizontalHeader()
        v_header = table.verticalHeader()

        table.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        table.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)

        table.setColumnCount(max_col)
        table.setRowCount(max_row)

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
            table.setItem(row, col, item)

            brush = QtGui.QBrush(q_color)
            item.setBackground(brush)
            self.item_dict[color_name] = item

        total_width = table.columnCount() * ICON_WIDTH
        total_height = table.rowCount() * ICON_HEIGHT
        logger.debug(
            'specified size = {} x {}'.format(total_width, total_height))

        table.setContentsMargins(0, 0, 0, 0)
        table.setFixedSize(QtCore.QSize(total_width, total_height))
        table.setSelectionMode(
            QtWidgets.QAbstractItemView.SelectionMode.NoSelection)
        table.setStyleSheet('QTableWidget { border: 0;}')
        table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        for c in range(table.columnCount()):
            table.setColumnWidth(c, ICON_WIDTH)
        for r in range(table.rowCount()):
            table.setRowHeight(r, ICON_HEIGHT)

        table.currentItemChanged.connect(self._table_current_item_changed)
        table.itemClicked.connect(self.set_item_color)
        # ----------------------------------------------------------------------

        set_members_display_layout.addWidget(table)
        set_members_display_layout.addStretch()

    def set_item_color(self):
        selected_items = selection.get_selected_items()
        if selected_items:
            for item in selected_items:
                display.set_color(item, self.color)

    def _table_current_item_changed(self, item):
        logger = logging.getLogger('_table_current_item_changed')
        logger.setLevel(logging.INFO)
        logger.debug('Current_item_changed: {}'.format(item))
        for color_name, table_item in self.item_dict.iteritems():
            if item is table_item:
                self.color = color_name

        logger.debug('self.color: {}'.format(self.color))

        self.set_item_color()
