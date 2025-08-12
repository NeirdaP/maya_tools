"""fix_skin Module."""
import pymel.core as pm

from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool



class CreateShowroom(AMTool):
    """<p><h3>Reset Selected Items' Attributes</h3></p>"""

    def __init__(self, toolbox):
        """Constructor."""
        super().__init__(toolbox)
        self.model = None

    def title(self):
        """Tool Title."""
        return 'Create Showroom'

    def icon(self):
        """Tool Icon."""
        return "showroom"

    def color(self):
        """Label Color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        from smks_core.src.maya.td import showroom
        from smks_core.src.qt.dialogs.input_dialogs.name_pattern_input_dialog\
            import NamePatternInputDialog
        selection = pm.ls(sl=True)

        input_dialog = NamePatternInputDialog(
            pre_filled='*:*position_anim, *:*ROOT_CTRL')
        if input_dialog.exec_():
            name_patterns_string_input = input_dialog.textValue()

            name_patterns_list = name_patterns_string_input.split(', ')

            showroom.create_showroom(
                camera=None,
                items=selection if selection else None,
                name_patterns=name_patterns_list,
                biggest_ref_frame=False)
        else:
            raise RuntimeError('Aborted by user')


CreateShowroom(get_toolbox_for(__file__))
