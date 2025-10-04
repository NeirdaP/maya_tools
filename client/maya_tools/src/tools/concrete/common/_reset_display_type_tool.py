from maya_tools.src.tools.abstract.am_tool import AMTool


class ResetDisplayTypeTool(AMTool):
    """
    <p><h3>
    Reset to (Normal: 0) the display type of every shape and transform in the
    scene.
    </h3></p><br>
    """
    _icon_name = "normal_display"

    def title(self):
        # return self.__class__.__name__
        return 'Rst_DispTyp'

    def color(self):
        return 220, 220, 0

    def run(self):
        print(f'Running {self}')
        super().run()
        from smks_core.src.maya.display import (get_items_with_display_type,
                                                set_items_display_type)
        results = get_items_with_display_type()
        set_items_display_type(results, 0, ignore_disabled=False)
