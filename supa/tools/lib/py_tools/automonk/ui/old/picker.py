import logging
from qtpy import QtGui, QtWidgets


class Picker(QtWidgets.QWidget):
    def __init__(self, control_center, parent=None):
        super(Picker, self).__init__(parent=parent)

        self.control_center = control_center

        self.logger = logging.getLogger('|')
        self.logger.setLevel(logging.DEBUG)

        layout = QtWidgets.QVBoxLayout()
        self.setLayout(layout)

        character_label = QtWidgets.QLabel('Character')
        layout.addWidget(character_label)

        character_combo_box = QtWidgets.QComboBox()
        layout.addWidget(character_combo_box)

        load_controllers_button = QtWidgets.QPushButton('Load controllers')
        load_controllers_button.clicked.connect(
            self.load_controllers_button_clicked)
        layout.addWidget(load_controllers_button)
        layout.addStretch()

    def load_controllers_button_clicked(self):
        '''
        Button callback
        '''
        logger = self.logger
        logger.debug('load_controllers_button_pushed')
        self.control_center.load_controllers()
