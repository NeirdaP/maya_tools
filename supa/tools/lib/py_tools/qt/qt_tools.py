import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.pipe import tools

reload(tools)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class Color():
    def __init__(self):
        self.red = (255, 0, 0)
        self.orange = (255, 150, 50)
        self.yellow = (255, 255, 127)
        self.green = (0, 255, 0)
        self.black = (0, 0, 0)
        self.grey = (88, 88, 88)


class CustomPalette(object):
    def __init__(self, color):
        super(CustomPalette, self).__init__()

        color_r, color_g, color_b = color
        qcolor = QtGui.QColor(color_r, color_g, color_b)
        black = QtGui.QColor(0, 0, 0)

        self.palette = QtGui.QPalette(qcolor)
        self.palette.setColor(QtGui.QPalette.Base, qcolor)
        self.palette.setColor(QtGui.QPalette.Text, black)

    def get(self):
        return self.palette


class FilePath(QtWidgets.QWidget):
    def __init__(self, model, parent=None):

        self.model = model
        super(FilePath, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()
        self.setLayout(layout)

        # File Path Elements --------------------------------------------------
        default_path_label = QtWidgets.QLabel('Default File Path')
        layout.addWidget(default_path_label)

        self.default_file_path_line = QtWidgets.QLineEdit()
        self.default_file_path_line.setReadOnly(True)
        layout.addWidget(self.default_file_path_line)

        override_path_check_box = QtWidgets.QCheckBox('Override File Path')
        override_path_check_box.stateChanged.connect(
            self._override_path_check_box_state_changed)
        layout.addWidget(override_path_check_box)

        self.override_file_path_line = QtWidgets.QLineEdit()
        self.override_file_path_line.textChanged.connect(
            self._override_file_path_line_changed)
        self.override_file_path_line.setDisabled(True)
        layout.addWidget(self.override_file_path_line)
        # ---------------------------------------------------------------------

        self.initialize()

    # QLineEdit.textChanged callbacks -----------------------------------------
    def _override_file_path_line_changed(self, text):
        self.model.overriding_file_path = text
        LOGGER.info(
            'self.model.overriding_file_path: {}'
            .format(self.model.overriding_file_path))
        if tools.check_file_exists(self.model.overriding_file_path):
            LOGGER.info('Overriding path exists')
            self.override_file_path_line.setPalette(
                CustomPalette(Color().green).get())
        else:
            LOGGER.info('Overriding path does not exist')
            self.override_file_path_line.setPalette(
                CustomPalette(Color().red).get())

    # QCheckBox.stateChanged callbacks ----------------------------------------
    def _override_path_check_box_state_changed(self, state):
        LOGGER.info('state: {}'.format(state))
        if state > 0:
            self.model.override_file_path = True
            self.default_file_path_line.setPalette(
                CustomPalette(Color().grey).get())
        else:
            self.model.override_file_path = False
            self.update_default_file_path_line()
        LOGGER.info(
            'self.model.override_file_path: {}'
            .format(self.model.override_file_path))
        self.update_overriding_file_path()

    def update_default_file_path_line(self, item=None):
        self.model.default_file_path = tools.get_default_file_path(
            self.model.scene_type, version=self.model.version, item=item)
        LOGGER.debug(
            'self.model.default_file_path: {}'
            .format(self.model.default_file_path))
        self.default_file_path_line.setText(self.model.default_file_path)
        if tools.check_file_exists(self.model.default_file_path):
            self.default_file_path_line.setPalette(
                CustomPalette(Color().green).get())
        else:
            self.default_file_path_line.setPalette(
                CustomPalette(Color().red).get())

    def update_overriding_file_path(self):
        # if not self.model.overriding_file_path:
        #     self.model.overriding_file_path = self.model.default_file_path
        self.override_file_path_line.setVisible(self.model.override_file_path)
        self.override_file_path_line.setEnabled(self.model.override_file_path)
        # self.override_file_path_line.setText(self.model.overriding_file_path)

    def initialize(self):
        self.update_default_file_path_line()
        self.update_overriding_file_path()
