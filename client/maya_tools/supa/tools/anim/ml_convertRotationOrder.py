from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class ConvertRotationOrder(AMTool):
    '''<p><h3>ConvertRoationOrder</h3>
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
    '''
    def __init__(self, toolbox):
        super().__init__(toolbox)

    def title(self):
        return 'Convert_RO'

    def icon(self):
        return "ml_convertRotationOrder"

    def color(self):
        return self.get_color('green')
        # return 220, 55, 55

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from maya_tools.supa.third_party.ml_tools import ml_convertRotationOrder, ml_utilities
        # keep ml_utilities imported as ml_convertRotationOrder needs it

        ml_convertRotationOrder.ui()


ConvertRotationOrder(get_toolbox_for(__file__))
