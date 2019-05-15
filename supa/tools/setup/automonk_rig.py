from supa.tools import RunMELTool, get_toolbox_for


class AutomonkRig(RunMELTool):

    def __init__(self, toolbox):
        super(AutomonkRig, self).__init__(toolbox)

    def title(self):
        return "AM Rig"

    def color(self):
        return 200, 90, 220

    def icon(self):
        return "automonk"

    def setup(self):
        import os
        import supa.tools.setup

        am_root = os.path.join(os.path.dirname(supa.tools.setup.__file__), "am")

        MAYA_SCRIPT_PATH = os.environ.get("MAYA_SCRIPT_PATH", "")
        MAYA_SCRIPT_PATH = MAYA_SCRIPT_PATH.split(':')

        if am_root not in MAYA_SCRIPT_PATH:
            MAYA_SCRIPT_PATH.append(am_root)
            os.environ["MAYA_SCRIPT_PATH"] = ';'.join(MAYA_SCRIPT_PATH)
        print MAYA_SCRIPT_PATH

    def get_mel_file(self):
        import os
        import supa.tools.setup

        am_root = os.path.join(os.path.dirname(supa.tools.setup.__file__), "am")

        return os.path.join(am_root, "ui", "Rigging", "AutoMonk.mel")

    def run(self, session, environment, context_oid):
        import maya.mel as mel

        mel.eval("source \"amSrc.mel\";")
        super(AutomonkRig, self).run(session, environment, context_oid)


AutomonkRig(get_toolbox_for(__file__))
