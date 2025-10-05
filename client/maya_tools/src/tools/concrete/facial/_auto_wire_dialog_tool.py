from maya_tools.src.tools.abstract.am_tool import AMTool


class AutoWireDialogTool(AMTool):
    """
    <p>
    <h3>Auto Wire Dialog</h3>
    <br>
    <b><i>
    Create a Wire system.
    </b></i>
    </p>
    """
    _icon_name = "auto_wire"

    def title(self):
        return 'Auto Wire'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()

        from maya_tools.src.lib.py_tools.features.auto_wire.controller import (
            Controller)
        my_controller_instance = Controller()
        my_controller_instance.show_view()

