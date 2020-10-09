from supa.tools import RunMELTool, get_toolbox_for


class XYWeightSave(RunMELTool):
    """
    <h3>yzWeightSave2</h3>
    <h5>DESCRIPTION</h5>
    <p>
    manage your skinClusters with black magic, now works with clusters!
    </p>
    """

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), os.path.splitext(
            os.path.basename(__file__))[0] + ".mel")

    def title(self):
        return "Save Weights"

    def color(self):
        return 189, 78, 99

    def icon(self):
        return "yz_weight_save"

    def run(self, session, environment, context_oid):
        import maya.mel

        super(XYWeightSave, self).run(session, environment, context_oid)
        maya.mel.eval("yzWeightSaveUI();")


XYWeightSave(get_toolbox_for(__file__))
