from smks_core.utils.python import logging_tools
import os
from qtpy import QtGui, QtWidgets, QtCore
from . import lib
from smks_core.pipe import path_tools
from supa.lib.py_tools.qt import smart_widgets as sw
from maya import cmds as mc
from smks_core.pipe import lib as pipe_lib

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


#  __             ___ ___ ___  ___
# |__)  /\  |    |__   |   |  |__
# |    /~~\ |___ |___  |   |  |___
class CustomPalette(object):
    """
    Custom Palette object that returns QPalette instance through a get
    public method.
    """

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
        """Get Q Palette."""
        return self.palette


#              ___  ___  __    ___
# |    | |\ | |__  |__  |  \ |  |
# |___ | | \| |___ |___ |__/ |  |
class CustomLineEdit(QtWidgets.QLineEdit):
    """
    Custom Line Edit that changes color depending on its text value.
    Turns Green when text value is ans existing file path and Red otherwise.
    """

    def __init__(self, *args, **kwargs):
        """Constructo."""
        super(CustomLineEdit, self).__init__(*args, **kwargs)
        self.textChanged.connect(self._update_palette)

    def changeEvent(self, event):
        """Set Disabled Override."""
        super(CustomLineEdit, self).changeEvent(event)
        if event.type() is QtCore.QEvent.Type.EnabledChange:
            LOGGER.debug('EnabledChange detected!')
            if self.isEnabled():
                self._update_palette()
                self.setReadOnly(False)
            else:
                self._update_palette()
                self.setReadOnly(True)
        else:
            LOGGER.debug('event type: {}'.format(event.type()))

    def _get_palette(self):
        if self.isEnabled():
            LOGGER.debug('Checking if self.text() exists...')
            LOGGER.debug('{}self.text(): {}'.format(SPACE, self.text()))

            exists = path_tools.check_file_exists(self.text())
            LOGGER.debug('{}exists: {}'.format(SPACE, exists))
            if exists:
                LOGGER.debug('Returning Green Palette')
                return CustomPalette(lib.GREEN).get()
            else:
                LOGGER.debug('Returning Red Palette')
                return CustomPalette(lib.RED).get()
        else:
            LOGGER.debug('Returning Grey Palette')
            return CustomPalette(lib.GREY).get()

    def _update_text(self, text):
        LOGGER.debug('text: {}'.format(text))
        LOGGER.debug('self.text(): {}'.format(self.text()))
        self._update_palette()

    def _update_palette(self):
        LOGGER.debug('Updating palette...')
        self.setPalette(self._get_palette())

    def setText(self, text):
        super(CustomLineEdit, self).setText(text)
        self._update_text(text)


#  ___         ___  __       ___
# |__  | |    |__  |__)  /\   |  |__|
# |    | |___ |___ |    /~~\  |  |  |
class FilePath(QtWidgets.QWidget):
    """File Path Holder Widget."""

    def __init__(self, label='File Path', parent=None):
        """Constructor."""
        super(FilePath, self).__init__(parent=parent)

        self._default_file_path = None
        self._scene_type = ''
        self._version = ''
        self._user_file_path = None

        self.setLayout(QtWidgets.QHBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        # File Path Elements --------------------------------------------------
        path_layout = QtWidgets.QVBoxLayout()
        path_layout.setContentsMargins(0, 0, 0, 0)
        if label:
            if not isinstance(label, basestring):
                raise TypeError(
                    'Label should either be of type string or unicode, got {}'
                    .format(type(label)))
            path_layout.addWidget(QtWidgets.QLabel(label))

        self.file_path_line = CustomLineEdit()
        if label:
            self.file_path_line.setToolTip(label)
        path_layout.addWidget(self.file_path_line)

        self.layout().addLayout(path_layout)

        buttons_placer_layout = QtWidgets.QVBoxLayout()
        buttons_placer_layout.addStretch()

        buttons_layout = QtWidgets.QHBoxLayout()
        buttons_placer_layout.addLayout(buttons_layout)

        buttons_layout.addWidget(
            sw.SmartButton(
                self._reset, icon=sw.SmartIcon('reset_attributes'),
                label=False))

        buttons_layout.addWidget(sw.SmartButton(
            self._browse, icon=sw.SmartIcon('browse'), label=False))

        self.layout().addLayout(buttons_placer_layout)

        self.initialize()

#  __   __   __   __   ___  __  ___    ___  __
# |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
# |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def item(self):
        return self._item

    @property
    def scene_type(self):
        return self._scene_type

    @property
    def version(self):
        return self._version

    @property
    def default_file_path(self):
        return self._default_file_path

    @property
    def user_file_path(self):
        return self._user_file_path

    @property
    def default_dirname(self):
        return os.path.dirname(self.default_file_path)

    @property
    def file_path(self):
        return self.file_path_line.text()

#  __   __              ___  ___           ___ ___       __   __   __
# |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
# |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _set_default_file_path(self):
        LOGGER.info('Setting default_file_path...')
        LOGGER.info(self.default_file_path)
        self.file_path_line.setText(str(self.default_file_path))

    def _set_user_file_path(self):
        LOGGER.info('Setting user_file_path...')
        LOGGER.info(self.user_file_path)
        self.file_path_line.setText(str(self.user_file_path))

    def _reset(self):
        """
        Restore default file path
        """
        self._set_default_file_path()

    def _browse(self):
        """
        Browse directory
        """
        file_filter = '*{}'.format(pipe_lib.SKIN_DATA_EXT)
        user_choice = mc.fileDialog2(
            startingDirectory=self.default_dirname, fileFilter=file_filter,
            fileMode=1)
        if user_choice:
            self._user_file_path = user_choice[0]
            self._set_user_file_path()

#  __        __          __            ___ ___       __   __   __
# |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
# |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def get_path_from_item(self, item):
        LOGGER.info('Getting path from item: \'{}\''.format(item))
        # return path_tools.get_default_file_path(
        #     self.scene_type, version=self.version, item=item)
        dvfp = path_tools.get_default_versionned_file_path(
            self.scene_type, version=self.version, item=item)
        LOGGER.info('default_versionned_file_path: {}'.format(dvfp))
        return dvfp

    def set_item(self, item):
        self._item = item
        # self.update_default_file_path_line(self._item)
        if self.item is not None:
            self._default_file_path = self.get_path_from_item(item)
        LOGGER.info('self._default_file_path: {}'.format(
            self._default_file_path))
        self._set_default_file_path()

    def set_scene_type(self, scene_type):
        self._scene_type = scene_type

    def set_version(self, version_name):
        self._version = version_name

    def initialize(self):
        """Initialize."""
        self.set_item(None)


def create_separator(
        shape=QtWidgets.QFrame.HLine, shadow=QtWidgets.QFrame.Sunken):
    sep = QtWidgets.QFrame()
    sep.setFrameShape(shape)
    sep.setFrameShadow(shadow)
    return sep
