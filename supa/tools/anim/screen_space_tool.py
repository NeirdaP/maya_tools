import os
from maya import mel
from supa.tools import RunMELTool, get_toolbox_for
# import sys


class ScreenSpaceTool(RunMELTool):
    """
    <p><h3>World Space 2</h3>
    <br>
    <b><i>
    Advanced animation tools for manipulating animation relative to screen
    space, including the ability to switch spaces to/from local space and
    screen space for any control.</b>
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
        super(ScreenSpaceTool, self).__init__(toolbox)

    def title(self):
        return "Screen_Tool"

    def icon(self):
        return "eblabs_screenSpace"

    def color(self):
        return self.get_color('blue')
        # return 255, 200, 255

    def get_mel_file(self):
        # import os
        from supa.third_party.eblabs_hub.ScreenSpace import scripts
        print 'os.path.dirname(scripts): {}'.format(os.path.dirname(scripts))
        return os.path.join(os.path.dirname(scripts), "eblabs_screenSpace.mel")

    def run(self, session, environment, context_oid):
        mel.eval('ebLabs_screenSpace;')


ScreenSpaceTool(get_toolbox_for(__file__))
