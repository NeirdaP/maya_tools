"""fix_skin Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class CreateShowroomTool(AMTool):
    """<p><h3>Reset Selected Items' Attributes</h3></p>"""
    _icon_name = "showroom"
    model = None

    def title(self):
        """Tool Title."""
        return 'Create Showroom'

    def color(self):
        """Label Color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run Tool."""
        from smks_core.src.pymel.core import showroom
        from smks_core.src.qt.dialogs.input_dialogs.name_pattern_input_dialog\
            import NamePatternInputDialog
        import pymel.core as pm
        selection = pm.ls(sl=True)

        input_dialog = NamePatternInputDialog(pre_filled='*:*position_anim, '
                                                         '*:*ROOT_CTRL')
        if input_dialog.exec_():
            name_patterns_string_input = input_dialog.textValue()

            name_patterns_list = name_patterns_string_input.split(', ')

            showroom.create_showroom(camera=None,
                                     items=selection if selection else None,
                                     name_patterns=name_patterns_list,
                                     biggest_ref_frame=False)
        else:
            raise RuntimeError('Aborted by user')
