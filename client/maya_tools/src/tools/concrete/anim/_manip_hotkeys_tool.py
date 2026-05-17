from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
from maya_tools.src.tools.abstract.am_tool import AMTool


class ManipHotkeysTool(AMTool):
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
    _icon_name = "keyboard"
    animation = None

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()

        import pymel.core as pm
        from smks_core.src.maya.ui.utils import toggle_manip_tool

        # Get the module name from the function
        module_name = toggle_manip_tool.__module__

        # Construct an import path using the module name and the function name
        import_cmd = f'from {module_name} import {toggle_manip_tool.__name__}'

        print('import_cmd: ', import_cmd)

        dialog = RoundedConfirmDialog('Are your sure you want to override your '
                               'current Maya Hotkeys: \n- Alt + W\n- Alt + E ?'
                               '\nThese new hotkeys will be stored in your M'
                               'aya prefs until your change or reset your '
                               'preferences.')
        if dialog.exec_():
            base_cmd = f'python("{import_cmd};'
            for mode, shortcut in (('Move', 'w'), ('Rotate', 'e')):
                mode_cmd = f'toggleManipTool(\'{mode}\')'
                name_cmd = pm.nameCommand(
                        f'toggle{mode}Tool',
                        command=f'python("{import_cmd};{mode_cmd}")',
                        annotation=f'toggle{mode}Tool Command')
                pm.hotkey(keyShortcut=shortcut, alt=True, name=name_cmd)
