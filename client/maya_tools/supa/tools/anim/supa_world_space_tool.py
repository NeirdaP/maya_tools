from maya_tools.supa.tools import Tool, get_toolbox_for


class SupaWorldSpaceTool(Tool):
    """
    <p><h3>Supa World Space</h3>
    <br>
    <b><i>Advanced animation tools for manipulating animation and switching
    between local, world space, and other parent spaces.</b>
    <br>
    Key Features
    Manipulate your animation in world, local or any other parent space.
    Really useful for fixing up foot sliding with cycled animation.
    Create mini rigs on the fly with existing animation.
    Animator friendly, can full bake or only use keyframes you the animator
    created.
    Efficient, can batch process multiple objects simultaneously.
    Super flexible and can be used on nearly any type of animation control or
    rig.</i></p>
    """

    def __init__(self, toolbox):
        super().__init__(toolbox)
        self.view = None
        self.controller = None

    def title(self):
        return "SupaWS"

    def icon(self):
        return "supa_logo"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        from maya_tools.supa.lib.py_tools.features.world_space_tool.view import View
        from maya_tools.supa.lib.py_tools.features.world_space_tool.controller import Controller
        self.view = View()
        self.controller = Controller(self.view)
        self.controller.show_view()


SupaWorldSpaceTool(get_toolbox_for(__file__))
