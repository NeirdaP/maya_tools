import os
from maya import mel
from maya_tools.src.tools.abstract.run_mel_tool import RunMELTool


class ScreenSpaceTool(RunMELTool):
    """
    <p><h3>World Space 2</h3>
    <br>
    <b><i>
    Advanced animation concrete for manipulating animation relative to screen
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
    _icon_name = "eblabs_screenSpace"

    def title(self):
        return "Screen_Tool"

    def color(self):
        return self.ToolColor.BLUE

    def get_mel_file(self):
        # import os
        from maya_tools.src.third_party.eblabs_hub.ScreenSpace import scripts
        directory = os.path.dirname(scripts.__file__)
        # print 'directory: {}'.format(directory)
        mel_path = os.path.join(directory, "eblabs_screenSpace.mel")
        mel_path = mel_path.replace('\\', '/')
        # print 'mel_path: {}'.format(mel_path)
        return mel_path

    def run(self):
        mel.eval('source "{}";'.format(self.get_mel_file()))
        mel.eval('ebLabs_screenSpace;')
