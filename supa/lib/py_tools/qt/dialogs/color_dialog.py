from qtpy import QtWidgets, QtGui
from smks_core.logging import LOGGER
from smks_core.utils.maya import display, lib, selection


class ColorDialog(QtWidgets.QDialog):
    """Color Picking Dialog."""

    def __init__(self, *args, **kwargs):
        """."""
        super(ColorDialog, self).__init__(*args, **kwargs)

        self.setWindowTitle('Pick a Color')

        max_row = 3
        colors = list(lib.MAYA_COLORS)
        max_col = len(colors) / max_row
        LOGGER.debug('max col = {} max row = {}'.format(max_col, max_row))

        self.setLayout(QtWidgets.QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.layout().setSpacing(0)
        col = 0
        row = 0
        self.item_dict = {}
        self.buttons = []
        for i, (color_name, rgb_code) in enumerate(colors):

            button = ColorButton(self, color_name)
            self.buttons.append(button)

            self.buttons[i].setContentsMargins(0, 0, 0, 0)
            col = i / 3
            row = i % 3
            self.layout().addWidget(self.buttons[i], row, col)

            # Set Button Color
            q_color = QtGui.QColor(
                rgb_code[0] * 255,
                rgb_code[1] * 255,
                rgb_code[2] * 255)
            self.buttons[i].setStyleSheet(
                'QPushButton {background-color: %s;}' % (q_color.name()))
            self.item_dict[color_name] = button


class ColorButton(QtWidgets.QPushButton):
    def __init__(self, dialog, color_name, *args, **kwargs):
        super(ColorButton, self).__init__(*args, **kwargs)
        self.color_name = color_name
        self.dialog = dialog
        LOGGER.debug('self.parent(): {}'.format(self.parent()))
        self.clicked.connect(self._set_item_color)

    def _set_item_color(self):
        """Set Item Color."""
        LOGGER.debug('self.color_name: {}'.format(self.color_name))

        selected_items = selection.get_selected_items()

        if selected_items:
            for item in selected_items:
                display.set_color(item, self.color_name)
            LOGGER.debug(
                "Succesfully set '{}' color on {} selected items.".format(
                    self.color_name, len(selected_items)))
        selection.select_items([])
        self.dialog.accept()


# class ColorPicker(QtWidgets.QWidget):
#     def __init__(
#             self, dialog=None, colors=list(lib.MAYA_COLORS),
#             max_row=3, parent=None):
#         super(ColorPicker, self).__init__(parent=parent)
