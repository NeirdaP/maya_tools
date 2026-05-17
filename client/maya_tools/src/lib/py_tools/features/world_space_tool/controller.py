# Core - Maya
from smks_core.src.maya.core.animation.helpers import (remove_world_space_leader)
from smks_core.src.maya.core.maya_selection_order_facade import (
    MayaSelectionOrderFacade)

# Pymel - Core
from smks_core.src.pymel.core.animation_utils import add_world_space_leader

# Core - Qt
from smks_core.src.qt.observer_pattern import connect_signals_to_slots

# Core - Pymel - Ui
from smks_core.src.pymel.ui.maya_pymel_scene_context import MayaPymelSceneContext


class Controller(MayaSelectionOrderFacade):
    def __init__(self, view):
        super().__init__()
        self._view = view

        self._maya_scene = MayaPymelSceneContext()

        self._signal_to_slots = {
            view.add_world_constraint_on_selected_clicked:
                self.add_world_constraint_on_selected,
            view.remove_world_constraint_on_selected_clicked:
                self.remove_world_constraint_on_selected,
        }
        connect_signals_to_slots(self._signal_to_slots)

    @property
    def view(self):
        return self._view

    @property
    def selected_transforms(self):
        return self._maya_scene.selected_transforms

    def show_view(self):
        self.view.show()

    def add_world_constraint_on_selected(self):
        """
        Add a World Space controller to constrain each selected item
        """
        for item in self.selected_transforms:
            add_world_space_leader(item)

    def remove_world_constraint_on_selected(self):
        """
        Remove any World Space controller that affects selected items
        """
        for item in self.selected_transforms:
            remove_world_space_leader(item)
