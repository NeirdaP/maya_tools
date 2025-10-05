from maya_tools.src.tools.abstract.run_mel_tool import RunMELTool


class YZWeightSaveTool(RunMELTool):
    """
    <p>
    <h3>yzWeightSave2</h3>
    <br>
    <b><i>
    Manage your skinClusters with black magic, now works with clusters!
    </i></b>
    </p>
    """
    _icon_name = "yz_weight_save_dialog"

    def get_mel_file(self):
        import os
        return os.path.join(os.path.dirname(__file__), os.path.splitext(
            os.path.basename(__file__))[0] + ".mel")

    def title(self):
        return "Save Weights"

    def color(self):
        return self.ToolColor.ORANGE

    def run(self):
        import maya.mel

        super().run()
        maya.mel.eval("yzWeightSaveUI();")
