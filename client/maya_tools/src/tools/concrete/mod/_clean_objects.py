from maya_tools.src.tools.abstract.am_tool import AMMELTool


class CleanObjectsTool(AMMELTool):
    """
    Clean selected object by exporting as an .obj file and re-importing it.
    """
    _icon_name = "clean"
    def title(self):
        return "CleanObjects"

    def color(self):
        return 60, 255, 255

    def get_mel_file(self):
        return "am/amCleanObject.mel"

    def run(self):
        import maya.mel as mel

        super().run()
        mel.eval("amCleanObjectsUser(`ls -sl`);")
