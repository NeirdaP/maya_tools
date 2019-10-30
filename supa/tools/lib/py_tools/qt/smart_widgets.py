import traceback
import logging
import maya.utils
from qtpy import QtCore, QtGui, QtWidgets
from . import utils
from supa.tools.lib.ressources import ressources_manager

# reload(utils)
# reload(ressources_manager)


class SmartIcon(QtGui.QIcon):
    def __init__(self, icon_name, parent=None):
        if not icon_name:
            raise RuntimeError(
                'Cannot create a SmartIcon without any icon_name.')
        if icon_name[0] == '_':
            icon_name = icon_name[1:]

        icon_path = ressources_manager.get_icon_path(icon_name)
        logging.debug('icon_path: {}'.format(icon_path))

        pixmap = QtGui.QPixmap(icon_path)
        scaled_pixmap = pixmap.scaled(
            QtCore.QSize(128, 128),
            QtCore.Qt.KeepAspectRatio,
            QtCore.Qt.SmoothTransformation)
        logging.debug('scaled_pixmap.size(): {}'.format(scaled_pixmap.size()))

        super(SmartIcon, self).__init__(scaled_pixmap, parent=parent)

        size = scaled_pixmap.size()
        logging.debug('Setting icon to size: {}'.format(size))
        # self.setIconSize(scaled_pixmap.size(size))
        logging.debug('self: {}'.format(self))


class SmartButton(QtWidgets.QPushButton):
    def __init__(
            self,
            callback,
            icon=None,
            label=True,
            smart_icon=False,
            parent=None):
        logging.debug('icon: {}'.format(icon))

        nice_name = utils.get_nice_name(callback)
        logging.debug('nice_name: {}'.format(nice_name))

        tool_tip = utils.get_tool_tip(callback)
        logging.debug('tool_tip: {}'.format(tool_tip))

        if smart_icon:
            icon = SmartIcon(callback.__name__)

        if isinstance(icon, QtGui.QIcon):
            if label:
                super(SmartButton, self).__init__(
                    text=nice_name, icon=icon, parent=parent)
            else:
                super(SmartButton, self).__init__(icon=icon, parent=parent)
        else:
            super(SmartButton, self).__init__(text=nice_name, parent=parent)
        logging.debug('self: {}'.format(self))

        self.clicked.connect(callback)
        self.setToolTip(tool_tip)


class ExpandingButton(SmartButton):
    '''
        Same as Smart Button but with Expanding Icon feature
    '''
    def __init__(self, callback, icon=None, label=True, parent=None):
        super(ExpandingButton, self).__init__(
            callback=callback, icon=icon, label=label, parent=parent)

        self.pad = 4     # padding between the icon and the button frame
        self.minSize = 8 # minimum size of the icon

        expand_policy = QtWidgets.QSizePolicy.Expanding
        size_policy = QtWidgets.QSizePolicy(expand_policy, expand_policy)
        self.setSizePolicy(size_policy)

    def paintEvent(self, event):

        painter = QtGui.QPainter()
        painter.begin(self)

        #---- get default style ----

        opt = QtWidgets.QStyleOptionButton()
        self.initStyleOption(opt)

        #---- scale icon to button size ----

        Rect = opt.rect

        h = Rect.height()
        w = Rect.width()
        iconSize = max(min(h, w) - 2 * self.pad, self.minSize)

        opt.iconSize = QtCore.QSize(iconSize, iconSize)

        #---- draw button ----

        self.style().drawControl(
            QtWidgets.QStyle.CE_PushButton, opt, painter, self)

        painter.end()
