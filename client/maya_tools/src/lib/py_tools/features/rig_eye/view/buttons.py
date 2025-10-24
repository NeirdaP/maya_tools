from qtpy import QtWidgets

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python.functions import get_tool_tip_from_function


class EditUVsButton(QtWidgets.QPushButton):
    """
    Custom subclassed QPushButton that is checkable and changes color when
    checked.
    """
    def __init__(self, callback, *args, **kwargs):
        super(EditUVsButton, self).__init__('Edit UVs', *args, **kwargs)
        expand_policy = QtWidgets.QSizePolicy.Expanding
        size_policy = QtWidgets.QSizePolicy(expand_policy, expand_policy)
        self.setSizePolicy(size_policy)
        self.setCheckable(True)
        self.setObjectName('EditUVsButton')
        self.setStyleSheet("""
            QPushButton#EditUVsButton:checked{
                background-color: rgb(0, 224, 0, 255);
                border: none;
                color: rgb(0, 0, 0, 255);
            }
        """)
        self.toggled.connect(callback)

        if not isinstance(callback, str):
            tool_tip = get_tool_tip_from_function(callback)
            LOGGER.debug(
                'tool_tip: {} (type: {})'.format(tool_tip, type(tool_tip)))
            LOGGER.debug('self.parent: {}'.format(self.parent()))
            LOGGER.debug('setting tooltip on : {} ...'.format(self))
            self.setToolTip(tool_tip)
            LOGGER.debug('toolTip is now: {} ...'.format(self.toolTip()))
