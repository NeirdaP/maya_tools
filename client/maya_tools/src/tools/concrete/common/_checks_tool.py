from maya_tools.src.tools.abstract.tool import Tool


class ChecksTool(Tool):
    _icon_name = 'checks'
    view = None


    def title(self):
        return "Checks"

    def color(self):
        return 166, 83, 0

    def run(self):
        """

        Args:
            session:
            environment:
            context_oid:

        Returns:
        """
        from maya_tools.src.lib.py_tools.features.sanity_check import (
            Controller)
        controller = Controller()
        self.view = controller.show_view()
