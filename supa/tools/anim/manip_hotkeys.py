from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool
from smks_core.utils.maya import animation
# from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_dialogs
import pymel.core as pm


class ManipHotkeys(AMTool):
    """
    <p><h3>ManipContext Toggle Hotkeys</h3>
    <br>
    Set Custom Hotkeys to your Maya prefs so that:<br>
    - Alt + W Toggles current Move Mode between Local, Object and World modes
    <br>
    - Alt + E Toggles current Rotate Mode between Object, World and Gimbal
    modes
    </p>
     """
    def __init__(self, toolbox):
        super(ManipHotkeys, self).__init__(toolbox)
        self.animation = None

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "keyboard"

    def color(self):
        return self.get_color('yellow')
        # return 220, 55, 55

    def run(self, session, environment, context_oid):
        super(ManipHotkeys, self).run(session, environment, context_oid)

        from smks_core.utils.python import logging_tools

        dialog = smart_dialogs.ConfirmDialog(
            'Are your sure you want to override your current Maya Hotkeys: '
            '\n- Alt + W\n- Alt + E ?\nThese new hotkeys will be stored in '
            'your Maya prefs until your change or reset your preferences.'
        )
        if dialog.exec_():
            LOGGER.debug('animation: {}'.format(animation))
            base_cmd = (
                'python("from smks_core.utils.maya import animation;'
                'animation.toggleManipTool(')
            for mode, shortcut in (('Move', 'w'), ('Rotate', 'e')):
                pm.hotkey(
                    keyShortcut=shortcut, alt=True, name=pm.nameCommand(
                        'toggle{}Tool'.format(mode),
                        command='{}\'{}\')")'.format(base_cmd, mode),
                        annotation='toggle{}Tool Command'.format(mode)))


ManipHotkeys(get_toolbox_for(__file__))
