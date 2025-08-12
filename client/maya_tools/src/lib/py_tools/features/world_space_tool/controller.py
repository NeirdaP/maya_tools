from smks_core.src.maya.animation.helpers import (add_world_space_leader,
                                                  remove_world_space_leader)
from smks_core.src.maya.facades.maya_selection_order_facade import (
    MayaSelectionOrderFacade)


class Controller(MayaSelectionOrderFacade):
    def __init__(self, view):
        super().__init__()
        self._view = view

    @property
    def view(self):
        return self._view

    def show_view(self):
        self.view.set_controller(self)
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
