from qtpy import QtGui, QtWidgets, QtCore
from smks_core.logging import LOGGER
from supa.lib.py_tools.qt import smart_widgets as sw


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

    def __init__(self, controller, *args, **kwargs):
        """Constructo."""
        super(CustomLineEdit, self).__init__(*args, **kwargs)
        self._controller = controller
        self.textChanged.connect(self._update_palette)

    @property
    def controller(self):
        return self._controller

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

    def _update_text(self, text):
        LOGGER.debug('text: {}'.format(text))
        LOGGER.debug('self.text(): {}'.format(self.text()))
        self._update_palette()

    def _get_palette(self):
        color = self.controller.get_color_from_path(
            self.text(), self.isEnabled())
        return CustomPalette(color).get()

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

    def __init__(self, controller, label='File Path', parent=None):
        """Constructor."""
        super(FilePath, self).__init__(parent=parent)

        self._controller = controller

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

        self.file_path_line = CustomLineEdit(self.controller)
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

        self._item = None
        self.controller.initialize(self)

#  __   __   __   __   ___  __  ___    ___  __
# |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
# |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def controller(self):
        return self._controller

    @property
    def item(self):
        return self.controller.item

    @property
    def scene_type(self):
        return self.controller.scene_type

    @property
    def version(self):
        return self.controller.version

    @property
    def default_file_path(self):
        return self.controller.default_file_path

    @property
    def user_file_path(self):
        return self.controller.user_file_path

    @property
    def file_path(self):
        return self.file_path_line.text()

#  __   __              ___  ___           ___ ___       __   __   __
# |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
# |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _reset(self):
        """
        Restore default file path
        """
        return self.controller.reset()

    def _browse(self):
        """
        Browse directory
        """
        return self.controller.browse()

#  __        __          __            ___ ___       __   __   __
# |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
# |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_text(self, text):
        self.file_path_line.setText(text)


def create_separator(
        shape=QtWidgets.QFrame.HLine, shadow=QtWidgets.QFrame.Sunken):
    sep = QtWidgets.QFrame()
    sep.setFrameShape(shape)
    sep.setFrameShadow(shadow)
    return sep
