import logging
from qtpy import QtGui, QtWidgets, QtCore
from . import lib, utils
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.maya import name
# reload(lib)
# reload(utils)
# reload(name)
# reload(tools)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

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


class CustomLineEdit(QtWidgets.QLineEdit):
    """Custom Line Edit."""

    def __init__(self, *args, **kwargs):
        """Constructo."""
        super(CustomLineEdit, self).__init__(*args, **kwargs)
        self.textChanged.connect(self._update_palette)

    def changeEvent(self, event):
        """Set Disabled Override."""
        super(CustomLineEdit, self).changeEvent(event)
        if event.type() is QtCore.QEvent.Type.EnabledChange:
            logging.debug('EnabledChange detected!')
            if self.isEnabled():
                self._update_palette()
                self.setReadOnly(False)
            else:
                self._update_palette()
                # self.setEnabled(True)
                self.setReadOnly(True)
        else:
            logging.debug('event type: {}'.format(event.type()))


    def _get_palette(self):
        if self.isEnabled():
            logging.info('Checking if self.text() exists...')
            logging.info('{}self.text(): {}'.format(SPACE, self.text()))

            exists = tools.check_file_exists(self.text())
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

    def _update_palette(self):
        self.setPalette(self._get_palette())


class FilePath(QtWidgets.QWidget):
    """File Path."""

    def __init__(self, model, parent=None):
        """Constructor."""
        self.model = model
        super(FilePath, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        # File Path Elements --------------------------------------------------
        self.default_path_label = QtWidgets.QLabel('Default File Path')
        layout.addWidget(self.default_path_label)

        self.default_file_path_line = CustomLineEdit()
        layout.addWidget(self.default_file_path_line)


        callback = self._override_file_path
        nice_name = utils.get_nice_name(callback)
        tool_tip = utils.get_tool_tip(callback)
        override_path_check_box = QtWidgets.QCheckBox(nice_name)
        override_path_check_box.setToolTip(tool_tip)
        override_path_check_box.stateChanged.connect(self._set_override_status)
        layout.addWidget(override_path_check_box)

        self.override_file_path_line = CustomLineEdit()
        self.override_file_path_line.setToolTip(tool_tip)
        layout.addWidget(self.override_file_path_line)
        # ---------------------------------------------------------------------

        self.initialize()

    # QLineEdit.textChanged callbacks -----------------------------------------
    def _override_file_path(self, text):
        """Override default file path with any valid path of your choice."""
        self.model.overriding_file_path = text
        LOGGER.info(
            'self.model.overriding_file_path: {}'
            .format(self.model.overriding_file_path))

    # QCheckBox.stateChanged callbacks ----------------------------------------
    def _set_override_status(self, state):
        logging.info('state: {}'.format(state))
        self.default_file_path_line.setDisabled(state)
        self.override_file_path_line.setEnabled(state)

    def update_default_file_path_line(self, item=None):
        """Update Default File Path Line."""
        item_short_name = name.get_short_name_from_item(item)
        self.model.default_file_path = tools.get_default_file_path(
            self.model.scene_type, version=self.model.version, item=item)
        LOGGER.debug(
            'self.model.default_file_path: {}'
            .format(self.model.default_file_path))
        self.default_file_path_line.setText(self.model.default_file_path)

    def update_override_file_path_line(self):
        """Update Override File Path Line."""
        self.override_file_path_line.setText(self.model.overriding_file_path)

    def initialize(self):
        """Initialize."""
        self.update_default_file_path_line()
        self.update_override_file_path_line()
        self._set_override_status(False)
