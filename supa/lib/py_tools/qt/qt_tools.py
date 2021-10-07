import logging
from qtpy import QtGui, QtWidgets, QtCore
from . import lib, utils
from smks_core.pipe import path_tools
from smks_core.pipe import lib as pipe_lib

SPACE = ' ' * 4


class CustomPalette(object):
    """Custom Palette."""

    def __init__(self, color):
        """Constructor."""
        super(CustomPalette, self).__init__()

        color_r, color_g, color_b = color
        qcolor = QtGui.QColor(color_r, color_g, color_b)
        black = QtGui.QColor(0, 0, 0)

        self.palette = QtGui.QPalette(qcolor)
        self.palette.setColor(QtGui.QPalette.Base, qcolor)
        self.palette.setColor(QtGui.QPalette.Text, black)

    def get(self):
        """Get palette."""
        return self.palette

# class CustomPathValidator(QtWidgets.QValidator):


class CustomLineEdit(QtWidgets.QLineEdit):
    """Custom Line Edit."""

    def __init__(self, *args, **kwargs):
        """Constructo."""
        super(CustomLineEdit, self).__init__(*args, **kwargs)
        # self.textChanged.connect(self._update_text)

    def changeEvent(self, event):
        """Set Disabled Override."""
        super(CustomLineEdit, self).changeEvent(event)
        if event.type() is QtCore.QEvent.Type.EnabledChange:
            logging.info('EnabledChange detected!')
            if self.isEnabled():
                self._update_palette()
                self.setReadOnly(False)
            else:
                self._update_palette()
                # self.setEnabled(True)
                self.setReadOnly(True)
        else:
            logging.info('event type: {}'.format(event.type()))

    def _get_palette(self):
        if self.isEnabled():
            logging.info('Checking if self.text() exists...')
            logging.info('{}self.text(): {}'.format(SPACE, self.text()))

            exists = path_tools.check_file_exists(self.text())
            logging.info('{}exists: {}'.format(SPACE, exists))
            if exists:
                logging.info('Returning Green Palette')
                return CustomPalette(lib.GREEN).get()
            else:
                logging.info('Returning Red Palette')
                return CustomPalette(lib.RED).get()
        else:
            logging.info('Returning Grey Palette')
            return CustomPalette(lib.GREY).get()

    def _update_text(self, text):
        logging.info('text: {}'.format(text))
        # self.setText(text.encode('unicode_escape'))
        logging.info('self.text(): {}'.format(self.text()))
        self._update_palette()

    def _update_palette(self):
        logging.info('Updating palette...')
        self.setPalette(self._get_palette())

    def setText(self, text):
        super(CustomLineEdit, self).setText(text)
        self._update_text(text)


class FilePath(QtWidgets.QWidget):
    """File Path."""

    def __init__(self, parent=None):
        """Constructor."""
        # self.model = model
        super(FilePath, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # File Path Elements --------------------------------------------------
        self.default_path_label = QtWidgets.QLabel('Default File Path')
        layout.addWidget(self.default_path_label)

        self.default_file_path_line = CustomLineEdit()

        callback = self._override_file_path
        nice_name = utils.get_nice_name(callback)
        tool_tip = utils.get_tool_tip(callback)
        self.override_path_check_box = QtWidgets.QCheckBox(nice_name)
        self.override_path_check_box.setToolTip(tool_tip)
        self.override_path_check_box.stateChanged.connect(
            self._set_override_status)

        self.override_file_path_line = CustomLineEdit()
        self.override_file_path_line.setToolTip(tool_tip)
        # ---------------------------------------------------------------------

        layout.addWidget(self.default_file_path_line)
        layout.addWidget(self.override_path_check_box)
        layout.addWidget(self.override_file_path_line)

        self.setLayout(layout)

        self._scene_type = ''
        self._version = ''

        self.initialize()

    @property
    def scene_type(self):
        return self._scene_type

    def set_scene_type(self, scene_type):
        self._scene_type = scene_type

    @property
    def version(self):
        return self._version

    @version.setter
    def version(self, version_name):
        self._version = version_name

    @property
    def default_file_path(self):
        return self.default_file_path_line.text()

    @property
    def overriding_file_path(self):
        return self.override_file_path_line.text()

    @property
    def file_path(self):
        if self.override_path_check_box.isChecked():
            return self.override_file_path_line.text()
        else:
            return self.default_file_path_line.text()

    # QLineEdit.textChanged callbacks -----------------------------------------
    def _override_file_path(self, text):
        """Override default file path with any valid path of your choice."""
        self.model.overriding_file_path = text
        logging.debug(
            'self.model.overriding_file_path: {}'
            .format(self.model.overriding_file_path))

    # QCheckBox.stateChanged callbacks ----------------------------------------
    def _set_override_status(self, state):
        logging.debug('state: {}'.format(state))
        self.default_file_path_line.setDisabled(state)
        self.override_file_path_line.setEnabled(state)

    def update_default_file_path_line(self, item=None):
        """Update Default File Path Line."""
        # item_short_name = name.get_item_short_name(item)
        logging.info('Updating self.model.default_file_path...')
        default_file_path = None
        if item is not None:
            default_file_path = path_tools.get_default_file_path(
                self.scene_type, version=self.version, item=item)
        logging.info('default_file_path: {}'.format(default_file_path))
        self.default_file_path_line.setText(str(default_file_path))

    def update_override_file_path_line(self, overriding_file_path):
        """Update Override File Path Line."""
        self.override_file_path_line.setText(overriding_file_path)

    def initialize(self):
        """Initialize."""
        self.update_default_file_path_line()
        self.update_override_file_path_line('')
        self._set_override_status(False)

    def set_default_path(self, text):
        self.default_file_path_line.setText(text)

    def set_override_path(self, text):
        self.override_file_path_line.setText(text)

    def set_override_state(self, state):
        self.override_path_check_box.setChecked(state)


def create_separator(
        shape=QtWidgets.QFrame.HLine, shadow=QtWidgets.QFrame.Sunken):
    sep = QtWidgets.QFrame()
    sep.setFrameShape(shape)
    sep.setFrameShadow(shadow)
    return sep
