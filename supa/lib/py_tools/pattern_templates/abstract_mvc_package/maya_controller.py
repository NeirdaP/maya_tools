from six import string_types
from smks_core.utils.python.properties import model_property
from smks_core.utils.maya.exceptions import SelectionError
from smks_core.utils.maya.selection import get_selected_transforms
from smks_core.utils.maya.selection import get_selected_joints
from smks_core.utils.maya.selection import get_selected_items
from smks_core.utils.maya.selection import get_selected_curves
from smks_core.utils.maya.selection import get_selected_items_of_type
from smks_core.utils.maya.selection import get_selected_items_of_shape_type
from smks_core.utils.maya import display
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.naming_conventions import get_convention
from smks_core.naming_conventions import get_convention_index
from .controller import AbstractMVCController


class MayaMVCController(AbstractMVCController):
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """
    def __init__(self, model, view):
        super(MayaMVCController, self).__init__(model, view)

    ui_naming_convention_name = model_property(
        'ui_naming_convention_name', DEFAULT_NAMING_CONVENTION_NAME)
    ui_side = model_property('ui_side', None)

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

    def set_naming_convention_name(self, naming_convention_name):
        """
        Set a new naming_convention name, from which naming_convention (
        instance) and naming_convention_index (int) properties will
        automatically be updated
        :param naming_convention_name: Name of a registered naming convention
        :type naming_convention_name: str
        :raise TypeError: if given naming_convention_name is not in string_types
        :rtype:
        """
        if not isinstance(naming_convention_name, string_types):
            raise TypeError('Expected a naming_convention_name, '
                            'got {}'.format(type(naming_convention_name)))
        self.ui_naming_convention_name = naming_convention_name

    @property
    def ui_naming_convention(self):
        """
        Return a naming convention instance based on the current value set in
        self.naming_convention_name
        :return: naming convention instance
        :rtype: NamingConvention
        """
        return get_convention(self.ui_naming_convention_name)

    @property
    def naming_convention_index(self):
        """
        Return a naming convention index based on the current value set in
        self.naming_convention_name
        :return: index
        :rtype: int
        """
        return get_convention_index(self.ui_naming_convention)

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
