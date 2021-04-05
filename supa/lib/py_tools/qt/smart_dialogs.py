import logging
try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance
from maya.OpenMayaUI import MQtUtil
from qtpy import QtCore, QtGui, QtWidgets
from . import style

Style = style.Style

SPACE = ' ' * 4


class DockableDialog(QtWidgets.QDialog):
    """Dockable Ui Class."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'smart_dialogs'

    def __init__(self, parent=None):
        """
        Constructor.

        Delete any previous instances that is detected.
        (Do this before parenting self to main window!)
        """
        self._maya_window = None
        self.delete_instances()

        super(DockableDialog, self).__init__(parent=parent or self.maya_window)
        # super(DockableDialog, self).__init__(*args, **kwargs)

        # Setup window's properties
        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)
        self.resize(10, 10)

    @property
    def maya_window(self):
        maya_main_window_ptr = MQtUtil.mainWindow()

        self._maya_window = wrapInstance(
            long(maya_main_window_ptr), QtWidgets.QMainWindow)
        # Important that it's QMainWindow, and not QWidget/QDialog
        return self._maya_window

    def closeEvent(self, event):
        """
        Sub-Classed closeEvent.

        If it's floating or docked, this will run and delete it self when it
        closes.
        You can choose not to delete it here so that you can still re-open it
        through the right-click menu, but do disable any callbacks/timers that
        will eat memory.
        """
        self.delete_instances()

    def delete_instances(self):
        """Delete any instances of this class."""
        # Go through main window's children to find any previous instances
        for obj in self.maya_window.children():
            if obj.objectName() == self.__class__.ui_name:
                # Compare object names
                # If they share the same name then remove it
                # Delete it for good
                obj.close()
                obj.setParent(None)
                obj.deleteLater()


class ProgressDialog(QtWidgets.QProgressDialog):
    def __init__(self, label_text, parent=None):
        super(ProgressDialog, self).__init__(parent=parent)
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
        self.setLabelText(label_text)
        self.setCancelButton(None)

        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint
        )
        self.show()


class Dialog(QtWidgets.QDialog):
    def __init__(self, message=None, *args, **kwargs):
        logging.debug('Dialog: {}'.format(Dialog))
        logging.debug('QtWidgets.QDialog: {}'.format(QtWidgets.QDialog))
        logging.debug('message: {}'.format(message))
        logging.debug('self: {}'.format(self))
        logging.debug('type(self): {}'.format(type(self)))
        super(Dialog, self).__init__(*args, **kwargs)
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
        self.setModal(True)

        self.setStyleSheet(Style.get_style(font='bold'))

        self.layout = QtWidgets.QVBoxLayout()

        # Label
        label = QtWidgets.QLabel(message)
        self.layout.addWidget(label)

        # Buttons
        self.buttons_widget = QtWidgets.QWidget()
        self.layout.addWidget(self.buttons_widget)

        self.buttons_layout = QtWidgets.QHBoxLayout()
        self.buttons_widget.setLayout(self.buttons_layout)

        self.accept_button = QtWidgets.QPushButton('Ok')
        self.accept_button.clicked.connect(self.accept)
        self.accept_button.setStyleSheet(
            Style.get_style(
                bg_color='green', text_color='dark grey', font='bold'))

        self.reject_button = QtWidgets.QPushButton('Cancel')
        self.reject_button.clicked.connect(self.reject)
        self.reject_button.setStyleSheet(
            Style.get_style(
                bg_color='red', text_color='dark grey', font='bold'))

        self.buttons_layout.addWidget(self.accept_button)

        self.setLayout(self.layout)

        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint
        )

    def ok_button_clicked(self):
        self.close()

    def cancel_button_clicked(self):
        self.close()


class ConfirmDialog(Dialog):
    """Confirm Dialog."""

    def __init__(self, message):
        """Constructor."""
        super(ConfirmDialog, self).__init__(message)
        self.buttons_layout.addWidget(self.reject_button)

        self.setStyleSheet(Style.get_style(
            bg_color='light yellow', text_color='dark grey', font='bold'))


class WarningDialog(Dialog):
    """Warning Dialog."""

    def __init__(self, message):
        """Constructor."""
        super(WarningDialog, self).__init__(message)
        self.setStyleSheet(Style.get_style(
            bg_color='yellow', text_color='dark grey', font='bold'))


class ErrorDialog(Dialog):
    """Error Dialog."""

    def __init__(self, message):
        """Constructor."""
        super(ErrorDialog, self).__init__(message)
        self.setStyleSheet(Style.get_style(
            bg_color='red', text_color='dark grey', font='bold'))


class InfoDialog(Dialog):
    """Error Dialog."""

    def __init__(self, message):
        """Constructor."""
        super(InfoDialog, self).__init__(message)
        self.setStyleSheet(Style.get_style(
            # bg_color='green',
            text_color='green', font='bold'))
        self.accept_button.setStyleSheet(
            Style.get_style(
                bg_color='green',
                text_color='dark grey', font='bold'))


class ThumbnailDialog(QtWidgets.QDialog):
    """Thumbnail Dialog."""

    def __init__(self, parent):
        """Constructor."""
        super(ThumbnailDialog, self).__init__()
        self.parent = parent
        offsetSize = self.parent.size()

        self._decoration_height = None
        self.winframe_w = 4
        self.winframe_h = 8

        self.setWindowTitle('Get Thumbnail')
        self.setWindowFlags(QtCore.Qt.CustomizeWindowHint)
        self.setWindowFlags(QtCore.Qt.WindowCloseButtonHint)
        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint
        )
        default_size = QtCore.QSize(100, 100)
        self.resize(default_size)
        self.setModal(True)

        self.move(
            self.parent.pos().x() + offsetSize.width() + 20,
            self.parent.pos().y() / 1.5)

        self.thumbnail_layout = QtWidgets.QVBoxLayout()
        self.thumbnail_layout.setContentsMargins(0, 0, 0, 0)
        self.thumbnail_layout.setSpacing(0)
        self.setLayout(self.thumbnail_layout)

        self.thumbnail_layout.addWidget(self.create_graphics_view())
        self.thumbnail_layout.addWidget(self.create_save_button())

    def create_graphics_view(self):
        """Create and return a new QGraphicsView."""
        self.graphics_view = QtWidgets.QGraphicsView(self)
        self.graphics_view.setHorizontalScrollBarPolicy(
            QtCore.Qt.ScrollBarAlwaysOff)
        self.graphics_view.setVerticalScrollBarPolicy(
            QtCore.Qt.ScrollBarAlwaysOff)
        self.graphics_view.setResizeAnchor(self.graphics_view.NoAnchor)
        self.graphics_view.setTransformationAnchor(self.graphics_view.NoAnchor)
        self.graphics_view.setAlignment(
            QtCore.Qt.AlignTop | QtCore.Qt.AlignLeft)
        self.graphics_view.setCursor(QtCore.Qt.SizeAllCursor)

        self.caputred_desktop = self.capture_desktop()
        self.graphics_scene = QtWidgets.QGraphicsScene()
        self.pixmap = self.graphics_scene.addPixmap(self.caputred_desktop)
        self.graphics_view.setScene(self.graphics_scene)

        return self.graphics_view

    def create_save_button(self):
        debug = 0
        self.save_button = QtWidgets.QPushButton('Save')
        self.save_button.setStyleSheet(
            Style.get_style(
                bg_color='green', text_color='dark grey', font='bold'))

        if debug:
            self.save_button.clicked.connect(self.save_button_clicked)
        else:
            self.save_button.clicked.connect(self.accept)
        return self.save_button

    def capture_desktop(self):
        desktop = QtWidgets.QApplication.desktop()
        self.desktop_pixmap = QtGui.QPixmap.grabWindow(
            desktop.winId(), 0, 0, desktop.width(), desktop.height())
        return self.desktop_pixmap

    def resizeEvent(self, QResizeEvent):
        """Subclassed resizeEvent."""
        current_width = self.width()
        current_height = self.height()

        ideal_width = current_width
        ideal_height = current_height

        if current_width > current_height:
            ideal_width = current_height
        elif current_height > current_width:
            ideal_height = current_width

        self.graphics_view.resize(ideal_width, ideal_height)

    def save_button_clicked(self):
        """Save."""
        print "save_button_clicked..."
        print "Graphics Size: {}".format(self.graphics_view.frameSize())

    def get_thumbnail(self):
        """Return Thumbnail pixmap."""
        thumbnail_pixmap = QtGui.QPixmap.grabWidget(self.graphics_view)
        return thumbnail_pixmap

    def moveEvent(self, event):
        """Redefined QWidget.moveEven()."""
        pos = event.pos()
        x = pos.x()
        y = pos.y()
        if self._decoration_height is None:
            style = self.style()
            self._decoration_height = style.pixelMetric(
                style.PM_TitleBarHeight)
            self.winframe_w = 3
        self.pixmap.setPos(
            -x - self.winframe_w,
            -y - self._decoration_height - self.winframe_h)


class InputDialog(QtWidgets.QInputDialog):
    """Input Dialog."""

    def __init__(self, option_label='', parent=None):
        """Constructor."""
        logging.debug('option_label: {}'.format(option_label))
        logging.debug('parent: {}'.format(parent))
        logging.debug('parent type: {}'.format(type(parent)))

        super(InputDialog, self).__init__(parent=parent)
        self.setLabelText('\n'.join([option_label, 'Please enter a name']))
        self.setTextValue('pre filled text')


class NameInputDialog(InputDialog):
    """Name Input Dialog."""

    def __init__(self, name='new_item', option_label='', parent=None):
        """Constructor."""
        logging.debug('name: {}'.format(name))
        logging.debug('option_label: {}'.format(option_label))
        logging.debug('parent: {}'.format(parent))
        super(NameInputDialog, self).__init__(
            option_label=option_label, parent=parent)
        self.setLabelText('Please enter a base name')
        self.setTextValue(name)


def input_dialog_test():
    """Test."""
    my_instance = InputDialog()
    if my_instance.exec_():
        user_input = my_instance.textValue()
        print user_input
