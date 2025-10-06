import os

from maya_tools.src.tools.abstract.run_mel_tool import RunMELTool


class SNCopyWorldSpaceTool(RunMELTool):
    """
    <h3>SN World Space</h3>
    <h5>DESCRIPTION</h5>
    <p>
    Copy and paste world space(translate and rotation) coordinates from one
    object to another.
    </p>
    <p>
    Choose your options of what channel to copy and paste.
    Select the target and hit paste.
    </p>
    <h5>AUTHORS</h5>
    <p>
     Sean Nolan - www.snolan.net
    </p>
    """
    _icon_name = "sn_copy_world_space"

    def title(self):
        return "SN Copy"

    def color(self):
        return 150, 55, 220

    def get_mel_file(self):
        # import os
        return os.path.join(os.path.dirname(__file__), "snWorldSpaceTool.mel")

    def run(self):
        import maya.mel as mel
        super().run()
        mel.eval('snWorldSpaceTool();')
