import traceback


from maya_tools.src.tools import UITool, get_toolbox_for


class ZoomPanCam(UITool):
    """
    <h3>Zoom Pan Cam</h3>
    """
    _view = None

    @property
    def view(self):
        return self._view

    def title(self):
        return "Zoom Pan Cam"

    def icon(self):
        return "cam"

    def color(self):
        return self.get_color('blue')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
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


ZoomPanCam(get_toolbox_for(__file__))
