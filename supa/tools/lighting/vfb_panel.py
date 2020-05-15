from supa.tools import RunMELTool, get_toolbox_for


class VFBPanel(RunMELTool):

    def __init__(self, toolbox):
        super(VFBPanel, self).__init__(toolbox)

    @classmethod
    def compute_export_path(cls):
        import os
        path = os.path.join(RunMELTool.compute_export_path(), "VFB", 'History')
        try:
            os.makedirs(path)
        except OSError:
            pass
        return path

    def title(self):
        return "VFB Panel"

    def icon(self):
        return "vfb"

    def color(self):
        return 214, 200, 158

    def get_mel_commands(self):
        import maya.cmds as cmds
        import os

        ocio_config = ""
        color_config = cmds.colorManagementPrefs(q=True, configFilePath=True)
        if color_config and os.path.exists(color_config):
            ocio_config = "vray vfbControl -srgb 0; vray vfbControl -ocio 1;" \
                          "vray vfbControl -loadocio \"%s\";" \
                          "vray vfbControl -ocioinputcolorspace \"%s\";" \
                          "vray vfbControl -ocioviewtransform \"Rec.709\";" % \
                          (color_config, cmds.colorManagementPrefs(q=True, renderingSpaceName=True))
        else:
            ocio_config = "vray vfbControl -srgb 1; vray vfbControl -ocio 0;"
        return ("vray showVFB;"
                "vray vfbControl -historytemppath \"%s\";"
                "vray vfbControl -history 1;" % self.compute_export_path().replace("\\", '/')) + ocio_config

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        cmds.loadPlugin('vrayformaya.mll')
        super(VFBPanel, self).run(session, environment, context_oid)


VFBPanel(get_toolbox_for(__file__))
