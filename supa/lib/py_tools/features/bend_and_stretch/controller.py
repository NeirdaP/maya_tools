from smks_core.src.maya.rigging.add_bend_and_stretch import add_bend_and_stretch
from smks_core.src.maya.selection.pymel import get_selected_joints
from smks_core.src.python.properties import model_property
from supa.lib.py_tools.base_mvc_pattern.controller import BaseMVCController


class BendAndStretchController(BaseMVCController):
    def __init__(self, model, view):
        super().__init__(model, view)
        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    bend_splits = model_property('bend_splits', 5)

    def add_bend_and_stretch(self):
        """Add a Bend and Stretch system on selected base and tip joints."""
        add_bend_and_stretch(get_selected_joints(), splits=self.bend_splits)