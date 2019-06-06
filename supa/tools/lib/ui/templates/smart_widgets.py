import logging
from qtpy import QtGui, QtWidgets
from ..tools import icons, utils
reload(icons)
reload(utils)


class SmartIcon(QtGui.QIcon):
    def __init__(self, icon_name, parent=None):
        logger = logging.getLogger('SmartIcon')
        logger.setLevel(logging.DEBUG)

        icon_path = icons.get_icon_path(icon_name)
        logger.debug('icon_path: {}'.format(icon_path))

        pixmap = QtGui.QPixmap(icon_path)

        super(SmartIcon, self).__init__(pixmap, parent=parent)
        logger.debug('self: {}'.format(self))


class SmartButton(QtWidgets.QPushButton):
    def __init__(self, callback, icon=None, parent=None):
        logger = logging.getLogger('SmartButton')
        logger.setLevel(logging.DEBUG)

        logger.debug('icon: {}'.format(icon))

        nice_name = utils.get_nice_name(callback)
        logger.debug('nice_name: {}'.format(nice_name))

        tool_tip = utils.get_tool_tip(callback)
        logger.debug('tool_tip: {}'.format(tool_tip))

        super(SmartButton, self).__init__(icon, nice_name, parent=parent)
        logger.debug('self: {}'.format(self))

        self.clicked.connect(callback)
        self.setToolTip(tool_tip)
