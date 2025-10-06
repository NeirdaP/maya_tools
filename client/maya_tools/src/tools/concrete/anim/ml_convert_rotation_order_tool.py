from maya_tools.src.tools.abstract.am_tool import AMTool


class ConvertRotationOrderTool(AMTool):
    """<p><h3>ConvertRoationOrder</h3>
    <br>
    <i>By Morgan Loomis
    <br>
    <b>Description</b>
    <br>
    This is a tool for changing the rotation order of an object while
    preserving keyed poses, for when you want to change the rotation order
    after you've already done animation, or don't want to alter the pose of an
    object.
    <b>Usage</b>
    <br>
    Run the UI. Select the objects with rotation orders you want to change,
    and press the button for the desired rotation order.</i>
    </p>
    """
    _icon_name = "ml_convertRotationOrder"

    def title(self):
        return 'Convert_RO'

    def color(self):
        return self.ToolColor.GREEN

    def run(self):
        super().run()
        # keep ml_utilities imported as ml_convertRotationOrder needs it
        from maya_tools.src.third_party.ml_tools.scripts import (
            ml_utilities, ml_convertRotationOrder)
        print(f'Required ml_utilities loaded from: {ml_utilities}')
        ml_convertRotationOrder.ui()
