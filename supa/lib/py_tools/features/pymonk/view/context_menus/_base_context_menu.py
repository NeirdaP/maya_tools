from qtpy.QtWidgets import QMenu, QAction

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

    def _add_constraint_switch_actions(self, constraint_switch_action_settings):
        """
        Creates a QAction with a sub QMenu attached and Sub QActions for every
        possible choice of the original enum attribute.
        """

        for callback, icon_name, choices in constraint_switch_action_settings:

            assert isinstance(icon_name, str), (f'Expected str icon_name, got '
                                                f'{icon_name} of type: '
                                                f'{type(icon_name)}.')
            assert isinstance(choices, dict), (f'Expected (EnumDict) choices, '
                                               f'got {choices} of type: '
                                               f'{type(choices)}.')

            icon = SmartIcon(icon_name)
            if isinstance(callback, str):
                self.addSection(icon, callback)
            else:
                self.addAction(icon, utils.get_nice_name(callback), callback)
                action = self.actions()[-1]
                tooltip = callback.__doc__
                if tooltip:
                    tooltip.strip()
                    action.setToolTip(tooltip)
                sub_menu = SubContextMenu()
                action.setMenu(sub_menu)

                for key, index in choices.items():
                    sub_menu.add_sub_action(lambda x=index, y=key: callback(x, y),
                                            icon_name,
                                            label=f'Switch to {key}',
                                            tooltip=f'Switch to {key}')


class SubContextMenu(BaseContextMenu):
    """Sub Context Menu meant to be used with multiple choice space switch enum functions"""

    def add_sub_action(self, callback, icon_name, label='', tooltip=''):
        icon = SmartIcon(icon_name)
        if isinstance(callback, str):
            self.addSection(icon, callback)
        else:
            if not label:
                label = utils.get_nice_name(callback)
            self.addAction(icon, label, callback)
            action = self.actions()[-1]
            if tooltip:
                tooltip.strip()
                action.setToolTip(tooltip)
