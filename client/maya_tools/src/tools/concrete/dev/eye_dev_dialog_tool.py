from maya_tools.src.tools.abstract.am_tool import AMTool


class EyeDevToolDialog(AMTool):
    """
    <p>
    <h3>Eye Rig Dialog</h3>
    <br>
    <b><i>
    Create a rigged Eye system.
    </b></i>
    </p>
    """
    _icon_name = "eye_dialog"

    def title(self):
        return 'Eye Dev'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        self.controller = EyeController()
        self.controller.create_dev_view()
