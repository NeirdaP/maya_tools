import os

from supa.tools import RunMELTool, get_toolbox_for


class SNCopyWorldSpace(RunMELTool):
    """
    <h3>SN World Space</h3>
    <h5>DESCRIPTION</h5>
    <p>
    Copy and paste world space(translate and rotation) coordinates from one object to another.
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

    def __init__(self, toolbox):
        super(SNCopyWorldSpace, self).__init__(toolbox)

    def title(self):
        return "SN Copy"

    def icon(self):
        return "sn_copy_world_space"

    def color(self):
        return 150, 55, 220

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), "snWorldSpaceTool.mel")

    def run(self, session, environment, context_oid):
        import maya.mel as mel
        super(SNCopyWorldSpace, self).run(session, environment, context_oid)
        mel.eval('snCopyWS')


SNCopyWorldSpace(get_toolbox_for(__file__))


class SNPasteWorldSpace(RunMELTool):
    """
    <h3>SN World Space</h3>
    <h5>DESCRIPTION</h5>
    <p>
    Copy and paste world space(translate and rotation) coordinates from one object to another.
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

    def __init__(self, toolbox):
        super(SNPasteWorldSpace, self).__init__(toolbox)

    def title(self):
        return "SN Paste"

    def icon(self):
        return "sn_paste_world_space"

    def color(self):
        return 150, 55, 220

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), "snWorldSpaceTool.mel")

    def run(self, session, environment, context_oid):
        import maya.mel as mel
        super(SNPasteWorldSpace, self).run(session, environment, context_oid)
        mel.eval('snPasteWS')


SNPasteWorldSpace(get_toolbox_for(__file__))
