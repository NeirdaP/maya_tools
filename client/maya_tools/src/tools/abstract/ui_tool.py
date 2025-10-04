from maya_tools.src.tools.abstract.tool import Tool


class UITool(Tool):

    WINDOW_NAME = "__UNNAMED__"
    win = ''

    def run(self):
        import maya.cmds as cmds
        # kill the script windows if it exist
        self.close()
        # Create Windows
        self.win = cmds.window(
            self.WINDOW_NAME, titleBarMenu=True, retain=True, menuBar=True,
            title=self.WINDOW_NAME, rtf=True)

    def close(self, *args):
        import maya.cmds as cmds
        try:
            if cmds.window(self.WINDOW_NAME, q=True, exists=True):
                cmds.showWindow(self.WINDOW_NAME)
                cmds.deleteUI(self.WINDOW_NAME)
        except Exception:
            pass
        try:
            if self.win:
                cmds.showWindow(self.win)
                cmds.deleteUI(self.win)
        except Exception:
            pass
