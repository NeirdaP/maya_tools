from supa.tools import RunMELTool, get_toolbox_for


class YZWeightSave(RunMELTool):
    """
    <p>
    <h3>yzWeightSave2</h3>
    <br>
    <b><i>
    Manage your skinClusters with black magic, now works with clusters!
    </i></b>
    </p>
    """

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), os.path.splitext(
            os.path.basename(__file__))[0] + ".mel")

    def title(self):
        return "Save Weights"

    def color(self):
        return self.get_color('orange')
        # return 189, 78, 99

    def icon(self):
        return "yz_weight_save_dialog"

    def run(self, session, environment, context_oid):
        import maya.mel

        super(YZWeightSave, self).run(session, environment, context_oid)
        maya.mel.eval("yzWeightSaveUI();")


YZWeightSave(get_toolbox_for(__file__))
