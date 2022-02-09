from smks_core.logging import LOGGER
from qtpy import QtCore, QtGui, QtWidgets
from supa.lib.py_tools.qt.styles import Style
from supa.lib.py_tools.qt.buttons import default_buttons


LABEL_STYLE = Style.get_style(
    q_class='QLabel', text_color='dark grey', font='bold')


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


class AbstractDialog(QtWidgets.QDialog):
    def __init__(self, *args, **kwargs):
        LOGGER.debug('AbstractDialog: {}'.format(AbstractDialog))
        LOGGER.debug('QtWidgets.QDialog: {}'.format(QtWidgets.QDialog))
        LOGGER.debug('self: {}'.format(self))
        LOGGER.debug('type(self): {}'.format(type(self)))
        super(AbstractDialog, self).__init__(*args, **kwargs)

        self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
        self.setModal(True)

        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)

        name = 'CustomDialog'
        self.setObjectName(name)
        new_style = Style.get_style(
            q_class='QDialog#{}'.format(name), font='bold')
        LOGGER.debug('Setting new_style (mother): {}'.format(new_style))
        # self.setStyleSheet(new_style)
        self.setAttribute(QtCore.Qt.WA_StyledBackground)

        LOGGER.debug(
            'self.styleSheet() (mother): {}'.format(self.styleSheet()))

        self.setLayout(QtWidgets.QVBoxLayout())

        # Buttons Layout ------------------------------------------------------
        self.buttons_layout = QtWidgets.QHBoxLayout()

        self.accept_button = default_buttons.OkButton(self.accept)
        self.reject_button = default_buttons.CancelButton(self.reject)

        self.buttons_layout.addWidget(self.accept_button)
        # ---------------------------------------------------------------------


class ReportDialog(AbstractDialog):
    """
    Report Dialog.
    QDialog Sublass that takes a title and a report list and displays each
    element in the report list in a specific color red for Exceptions, green
    for strings
    """

    def __init__(self, report, title='Report', *args, **kwargs):
        """Constructor.
        :param report: list of either string (success) or exceptions
        """
        super(ReportDialog, self).__init__(*args, **kwargs)
        # self.layout().setContentsMargins(0, 0, 0, 0)

        self.setObjectName('ReportDialog')
        css_style = Style.get_style(
            q_class='QDialog#{}'.format(self.objectName()),
            bg_color='light yellow', text_color='dark grey', font='bold')
        LOGGER.debug('Setting css_style: {}'.format(css_style))
        self.setStyleSheet(css_style)

        LOGGER.debug('self.parent: {} ({})'.format(
            self.parent(), type(self.parent())))

        # Title ---------------------------------------------------------------
        title_layout = QtWidgets.QVBoxLayout()

        title_label = QtWidgets.QLabel(title)
        css_style = Style.get_style(
            q_class='QLabel', bg_color='light yellow', text_color='dark grey',
            font='bold')
        title_label.setStyleSheet(css_style)
        title_layout.addWidget(title_label)
        self.layout().addLayout(title_layout)
        # ---------------------------------------------------------------------

        # Report --------------------------------------------------------------
        report_widget = QtWidgets.QWidget()
        report_widget.setObjectName('ReportWidget')
        css_style = Style.get_style(
            q_class='QWidget#{}'.format(report_widget.objectName()),
            bg_color='dark grey')
        LOGGER.debug('Setting css_style: {}'.format(css_style))
        report_widget.setStyleSheet(css_style)

        report_layout = QtWidgets.QVBoxLayout()
        for line in report:
            label = QtWidgets.QLabel(str(line))
            if isinstance(line, Exception):
                LOGGER.info('Exception: {}'.format(str(line)))
                css_style = Style.get_style(
                    q_class='QLabel', text_color='orange', font='bold')
            elif isinstance(line, basestring):
                LOGGER.info('String: {}'.format(line))
                css_style = Style.get_style(
                    q_class='QLabel', text_color='green', font='bold')
            else:
                LOGGER.error('Unexpected report line of type {}'.format(
                    type(line)))
            label.setStyleSheet(css_style)
            report_layout.addWidget(label)

        report_layout.addLayout(self.buttons_layout)
        report_widget.setLayout(report_layout)

        self.layout().addWidget(report_widget)


class AbstractConfirmDialog(AbstractDialog):
    def __init__(self, message=None, center=False, *args, **kwargs):
        LOGGER.debug('message: {}'.format(message))
        super(AbstractConfirmDialog, self).__init__(*args, **kwargs)

        # Label
        label = QtWidgets.QLabel(str(message))
        label.setStyleSheet(LABEL_STYLE)
        if center:
            label.setAlignment(QtCore.Qt.AlignTop | QtCore.Qt.AlignCenter)

        self.layout().addWidget(label)
        self.layout().addLayout(self.buttons_layout)


class ConfirmDialog(AbstractConfirmDialog):
    """Confirm Dialog."""

    def __init__(self, message, *args, **kwargs):
        """Constructor."""
        super(ConfirmDialog, self).__init__(message, *args, **kwargs)
        self.buttons_layout.addWidget(self.reject_button)

        self.setObjectName('ConfirmDialog')
        css_style = Style.get_style(
            q_class='QDialog#{}'.format(self.objectName()),
            bg_color='light yellow', text_color='dark grey', font='bold')
        LOGGER.debug('Setting css_style: {}'.format(css_style))
        self.setStyleSheet(css_style)

        LOGGER.debug('self.parent: {} ({})'.format(
            self.parent(), type(self.parent())))


class WarningDialog(AbstractConfirmDialog):
    """Warning Dialog."""

    def __init__(self, message):
        """Constructor."""
        super(WarningDialog, self).__init__(message)
        self.setStyleSheet(Style.get_style(
            bg_color='yellow', text_color='dark grey', font='bold'))


class ErrorDialog(AbstractConfirmDialog):
    """Error Dialog."""

    def __init__(self, message):
        """Constructor."""
        super(ErrorDialog, self).__init__(message)
        self.setStyleSheet(Style.get_style(
            bg_color='red', text_color='dark grey', font='bold'))


class InfoDialog(AbstractConfirmDialog):
    """Error Dialog."""

    def __init__(self, message, center=False):
        """Constructor."""
        super(InfoDialog, self).__init__(message, center=center)

        self.setObjectName('InfoDialog')
        css_style = Style.get_style(
            q_class='QDialog#{}'.format(self.objectName()),
            bg_color='light yellow', text_color='dark grey', font='bold')
        LOGGER.debug('Setting css_style: {}'.format(css_style))
        self.setStyleSheet(css_style)

        # self.accept_button.setStyleSheet(
        #     Style.get_style(
        #         bg_color='green',
        #         text_color='dark grey', font='bold'))


class ChoiceDialog(QtWidgets.QDialog):
    def __init__(self, message, items, *args, **kwargs):
        """Constructor."""
        super(ChoiceDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.list_widget = QtWidgets.QListWidget()
        self._items = items
        self._item_names = [
            item.nodeName(stripNamespace=True) for item in self._items]
        self.list_widget.addItems(self._item_names)
        self.layout().addWidget(self.list_widget)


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
        LOGGER.info("save_button_clicked...")
        LOGGER.info("Graphics Size: {}".format(self.graphics_view.frameSize()))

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
