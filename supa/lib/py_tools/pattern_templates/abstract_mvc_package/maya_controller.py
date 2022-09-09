from smks_core.logging import LOGGER, SPACE
from .controller import AbstractMVCController
from smks_core.utils.maya.exceptions import SelectionError
from smks_core.utils.maya.selection import get_selected_transforms
from smks_core.utils.maya.selection import get_selected_joints
from smks_core.utils.maya.selection import get_selected_items
from smks_core.utils.maya.selection import get_selected_curves
from smks_core.utils.maya.selection import get_selected_items_of_type
from smks_core.utils.maya.selection import get_selected_items_of_shape_type
from smks_core.utils.maya import display
from smks_core import naming_conventions


class MayaMVCController(AbstractMVCController):
    def __init__(self, model, view):
        super(MayaMVCController, self).__init__(model, view)

    @property
    def selected_items(self):
        selected_items = get_selected_items()
        if not selected_items:
            raise SelectionError('Please select at least one item node.')
        return selected_items

    @property
    def ordered_selected_items(self):
        selected_items = get_selected_items(os=True, fl=True)
        if not selected_items:
            raise SelectionError('Please select at least one item node.')
        return selected_items

    @property
    def selected_transforms(self):
        selected_transforms = get_selected_transforms()
        if not selected_transforms:
            raise SelectionError('Please select at least one transform node.')
        return selected_transforms

    @property
    def selected_cameras(self):
        return get_selected_items_of_type('camera')

    @property
    def naming_convention(self):
        """
        Return a naming convention instance based on the current value set in
        self.naming_convention_name
        :return: naming convention instance
        :rtype: NamingConvention
        """
        return naming_conventions.get_convention(self.naming_convention_name)

    @property
    def naming_convention_index(self):
        """
        Return a naming convention index based on the current value set in
        self.naming_convention_name
        :return: index
        :rtype: int
        """
        return naming_conventions.get_convention_index(self.naming_convention)

    @property
    def selected_joints(self):
        selected_joints = get_selected_joints()
        if not selected_joints:
            raise SelectionError('Please select at least one joint node.')
        return selected_joints

    @property
    def selected_curves(self):
        return get_selected_curves()

    @property
    def selected_ffd(self):
        # selected_ffd = selection.get_selected_items_of_type('lattice')
        selected_ffd = get_selected_items_of_shape_type('lattice')
        if selected_ffd:
            if len(selected_ffd) > 1:
                display.message('Using only the last selected ffd')
            return selected_ffd[-1]
        else:
            raise RuntimeError('Please select a ffd first.')
