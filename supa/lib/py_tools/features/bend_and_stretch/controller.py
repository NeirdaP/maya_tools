from smks_core.logging import LOGGER, SPACE
from smks_core.utils.python.properties import model_property
from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    MayaMVCController
from smks_core.rigging import add_bend_and_stretch


class BendAndStretchController(MayaMVCController):
    def __init__(self, model, view):
        super(BendAndStretchController, self).__init__(model, view)
        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    bend_splits = model_property('bend_splits', 5)

    def add_bend_and_stretch(self):
        """Add a Bend and Stretch system on selected base and tip joints."""
        add_bend_and_stretch.add_bend_and_stretch(
            self.selected_joints, splits=self.bend_splits)