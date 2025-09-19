import traceback

from maya_tools.src.tools import UITool, get_toolbox_for


class ZoomPanCam(UITool):
    """
    <h3>Zoom Pan Cam</h3>
    """
    WINDOW_NAME = "Zoom Pan Cam"

    def title(self):
        return "Zoom Pan Cam"

    def icon(self):
        return "cam"

    def color(self):
        return self.get_color('blue')

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        super().run(session, environment, context_oid)
        try:
            from maya_tools.src.lib.py_tools.features.zoom_pan_cam import (
                run_zoom_pan_cam)
            self.win = run_zoom_pan_cam()
        except Exception as e:
            traceback.print_exc()


ZoomPanCam(get_toolbox_for(__file__))
