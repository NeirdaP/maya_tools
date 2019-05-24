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
        return "vray showVFB;" \
               "vray vfbControl -historytemppath \"%s\";" \
               "vray vfbControl -history 1;" \
               % self.compute_export_path().replace("\\", '/')

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        cmds.loadPlugin('vrayformaya.mll')
        super(VFBPanel, self).run(session, environment, context_oid)


VFBPanel(get_toolbox_for(__file__))
