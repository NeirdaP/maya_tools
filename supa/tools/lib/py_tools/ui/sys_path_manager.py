from qtpy import QtGui, QtWidgets
import sys
import logging

SPACE = ' ' * 4


class SysPathManagerUi(QtWidgets.QWidget):
    def __init__(self):
        super(SysPathManagerUi, self).__init__()

        # Logger
        self.logger = logging.getLogger(__name__)

        # Layout
        layout = QtWidgets.QVBoxLayout()
        self.setWindowTitle('sys.path manager')
        self.setLayout(layout)

        # Update Button
        update_button = QtWidgets.QPushButton('Refresh...')
        update_button.setStyleSheet(
            "QPushButton { background-color: green; color : black }")
        update_button.clicked.connect(self.update_button_clicked)
        layout.addWidget(update_button)

        # List Widget
        self.list_widget = QtWidgets.QListWidget()
        self.list_widget.setSelectionMode(
            QtWidgets.QAbstractItemView.MultiSelection)
        layout.addWidget(self.list_widget)

        # Remove Button
        remove_button = QtWidgets.QPushButton(
            'Remove selected from sys.path...')
        remove_button.setStyleSheet(
            "QPushButton { background-color: red; color : black }")
        remove_button.clicked.connect(self.remove_button_clicked)
        layout.addWidget(remove_button)

        self.initialize()

    def _update_list_widget(self):
        self.list_widget.clear()
        paths = sys.path
        for path in paths:
            list_widget_item = QtWidgets.QListWidgetItem(path)
            self.list_widget.addItem(list_widget_item)

        return self.list_widget

    def update_button_clicked(self):
        self._update_list_widget()

    def remove_button_clicked(self):
        logger = logging.getLogger('remove_button_clicked')
        logger.setLevel(logging.DEBUG)
        selected_items = self.list_widget.selectedItems()
        if not selected_items:
            logger.warning('No path to remove was selected.')
            return False

        logger.debug('selected_items')
        removed_paths = []
        for item in selected_items:
            path = item.text()
            logger.debug('{}- {}'.format(SPACE, path))
            if path in sys.path:
                removed_paths.append(path)
                sys.path.remove(path)
                self.logger.debug('removed path: {}'.format(path))
            else:
                self.logger.warning('This path is not in sys.path.')

        self.logger.info(
            'Removed successfully {}/{} path from sys.path.'.format(
                len(removed_paths), len(selected_items)))

        self._update_list_widget()

    def initialize(self):
        self._update_list_widget()

    def run(self):
        self.show()
