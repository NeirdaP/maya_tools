from qtpy.QtWidgets import QMenu

from smks_core.logging import LOGGER

from supa.lib.py_tools.qt import utils

from supa.lib.py_tools.qt.smart_widgets import SmartIcon


class BaseContextMenu(QMenu):
    def __init__(self, *args, **kwargs):
        super(BaseContextMenu, self).__init__(*args, **kwargs)
        self._controller = None
        self.setToolTipsVisible (True)

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller

    def _add_actions(self, action_settings):
        for callback, icon_name in action_settings:
            icon = SmartIcon(icon_name)
            if isinstance(callback, str):
                self.addSection(icon, callback)
            else:
                self.addAction(icon, utils.get_nice_name(callback),
                               callback)
                action = self.actions()[-1]
                tooltip = callback.__doc__
                if tooltip:
                    tooltip.strip()
                LOGGER.debug(f'Setting tooltip {tooltip} to QAction {action}')
                action.setToolTip(tooltip)


class SubContextMenu(BaseContextMenu):
    pass
