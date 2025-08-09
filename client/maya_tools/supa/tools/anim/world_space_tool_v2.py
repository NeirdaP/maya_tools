from maya_tools.supa.tools import Tool, get_toolbox_for
# import sys


class WorldSpaceToolV2(Tool):
    """
    <p><h3>World Space 2</h3>
    <br>
    NOT WORKING FOR MAYA 2022
    <b><i>Advanced animation tools for manipulating animation and switching
    between local, world space, and other parent spaces.</b>
    <br>
    Key Features
    Manipulate your animation in world, local or any other parent space.
    Really useful for fixing up foot sliding with cycled animation.
    Create mini rigs on the fly with existing animation.
    Animator friendly, can full bake or only use keyframes you the animator
    created.
    Effecient, can batch process multiple objects simulataneously.
    Super flexible and can be used on nearly any type of animation control or
    rig.</i></p>
    """

    def __init__(self, toolbox):
        super(WorldSpaceToolV2, self).__init__(toolbox)

    def title(self):
        return "WS_Tool_v2"

    def icon(self):
        return "eblabs_worldSpaceTools"

    def color(self):
        return self.get_color('red')
        # return 255, 200, 255

    def run(self, session, environment, context_oid):
        # install_path = 'E:\\system\\profiles\\simonk\\Documents\\maya\\scripts'
        # package_id = 'WorldSpaceTools'

        # if not install_path in sys.path:
        #     sys.path.append(install_path)
        import supa.third_party.eblabs_hub.WorldSpaceTools.scripts.worldspace \
            as tool
        tool.window.load()


WorldSpaceToolV2(get_toolbox_for(__file__))
