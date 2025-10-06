from maya_tools.src.tools.abstract.ui_tool import UITool


class ZoomPanCamTool(UITool):
    """
    <h3>Zoom Pan Cam</h3>
    """
    _icon_name = "cam"
    _view = None

    def title(self):
        return "Zoom Pan Cam"

    def color(self):
        return self.ToolColor.BLUE

    def run(self):
        super().run()
        import traceback
        try:
            from maya_tools.src.lib.py_tools.features.zoom_pan_cam.facade\
                import ZoomPanCamToolFacade
            print(1)
            facade = ZoomPanCamToolFacade()
            print(2)
            self._view = facade.run()
            print(3)
        except Exception as e:
            traceback.print_exc()
