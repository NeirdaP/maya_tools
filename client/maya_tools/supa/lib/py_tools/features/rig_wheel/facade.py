from maya_tools.supa.lib.py_tools.features.rig_wheel.controller import RigWheelController
from maya_tools.supa.lib.py_tools.features.rig_wheel.model import RigWheelViewModel
from maya_tools.supa.lib.py_tools.features.rig_wheel.view import RigWheelMayaWidget


class RigWheelFacade:
    icon_name = RigWheelMayaWidget.icon_name

    def __init__(self):
        model = RigWheelViewModel()
        self._view = RigWheelMayaWidget()
        self._controller = RigWheelController(model, self._view)

    def run(self):
        self._controller.show_view()
