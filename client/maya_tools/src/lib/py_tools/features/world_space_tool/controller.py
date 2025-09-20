from smks_core.src.maya.animation.helpers import (add_world_space_leader,
                                                  remove_world_space_leader)
from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade
from smks_core.src.maya.facades.maya_selection_order_facade import (
    MayaSelectionOrderFacade)
from smks_core.src.qt.observer_pattern import connect_signals_to_slots


class Controller(MayaSelectionOrderFacade):
    def __init__(self, view):
        super().__init__()
        self._view = view

        self._maya_scene = MayaSceneFacade()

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
