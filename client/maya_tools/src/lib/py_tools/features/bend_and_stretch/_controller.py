# Core
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.qt.observer_pattern import connect_signals_to_slots

# Maya Tools
from maya_tools.src.lib.py_tools.base_mvc_pattern.controller import (
    BaseMVCController)
from maya_tools.src.lib.py_tools.features.bend_and_stretch._model import (
    BendAndStretchModel)
from maya_tools.src.lib.py_tools.features.bend_and_stretch._view import (
    BendAndStretchMayaWidget)

from smks_core.src.pymel.core.nodes.selection import get_selected_joints
from smks_core.src.pymel.core.add_bend_and_stretch import (
    add_bend_and_stretch)


class BendAndStretchController(BaseMVCController):
    def __init__(self, model: BendAndStretchModel,
                 view: BendAndStretchMayaWidget):
        super().__init__(model, view)

        view.set_splits_amount(self._model.bend_and_stretch_splits)
        signals_to_slots = {
            # view.: model.,
            view.add_bend_and_stretch_clicked: self.add_bend_and_stretch,
            view.bend_and_stretch_splits_changed:
                model.set_bend_and_stretch_splits,
        }
        connect_signals_to_slots(signals_to_slots)

        self.print_model()

    def add_bend_and_stretch(self):
        """Add a Bend and Stretch system on selected base and tip joints."""
        selected_joints = get_selected_joints()
        LOGGER.info(f'Adding bend and stretch on: {len(selected_joints)} '
                    f'joints: {selected_joints}')
        LOGGER.info(f'splits: {self._model.bend_and_stretch_splits}')
        add_bend_and_stretch(selected_joints,
                             splits=self._model.bend_and_stretch_splits)
