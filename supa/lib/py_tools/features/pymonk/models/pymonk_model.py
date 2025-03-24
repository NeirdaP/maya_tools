from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.maya.naming_conventions.constants import \
    DEFAULT_NAMING_CONVENTION_NAME
from smks_core.src.maya.naming_conventions.sides import SideName, MIRROR_SIDES
from smks_core.src.python.maths.vectors.data_formats import Vector3
from supa.lib.py_tools.base_mvc_pattern.model import BaseMVCModel

from smks_core.src.logging import LOGGER
from smks_core.src.python.object_types import check_type


class PymonkModel(BaseMVCModel):
    """
    Meta Model that centralises all different models needed for the different
    Pymonk graph views.
    """

    def __init__(self):
        super().__init__()
        # Pymonk
        self._ui_naming_convention_name: str = DEFAULT_NAMING_CONVENTION_NAME

        # check boxes
        self._ignore_referenced_roots = True
        self._constraint_msh_grp: bool = False
        self._auto_refresh: bool = True
        self._create_fly: bool = False
        self._create_cog: bool = False
        self._memory_locs: bool = False
        self._protected_groups: bool = True
        self._delete_protected_groups: bool = False
        self._delete_memory_locs: bool = False
        self.read_only = False  # Is the view read only? True for Pycoeur
        self._refresh = True  # Deprecated (used when changing tabs)

        # vectors
        self._mirror_vector: Vector3 = MIRROR_VECTOR

        self._from_side: SideName = SideName.LEFT  # mirror from this side

        # self._positions_to_update = []  # Deprecated
        # self._sizes_to_update = []  # Deprecated

        # Pycoeur
        self._current_root_limb_model_index = 0  # used when multiple roots

    # region Properties

    @property
    def auto_refresh(self) -> bool:
        """
        Set to True to automatically refresh the Graph view when tab changes.
        """
        return self._auto_refresh

    @property
    # @measure_elapsed_time
    def current_root_limb_model_index(self):
        """
        integer property stored through a private attribute in the PymonkModel.
        Returns:
            stored index for the current root limb models
        """
        return self._current_root_limb_model_index

    @property
    def constraint_msh_grp(self):
        return self._constraint_msh_grp

    @constraint_msh_grp.setter
    def constraint_msh_grp(self, value):
        check_type(value, int, 'constraint_msh_grp value')
        self._constraint_msh_grp = value

    @property
    def create_fly(self):
        return self._create_fly

    @create_fly.setter
    def create_fly(self, value):
        check_type(value, int, 'create_fly value')
        self._create_fly = value
        LOGGER.info(f'self.create_fly: {self.create_fly}')

    @property
    def create_cog(self):
        return self._create_cog

    @create_cog.setter
    def create_cog(self, value):
        check_type(value, int, 'create_cog value')
        self._create_cog = value
        LOGGER.info(f'self.create_cog: {self.create_cog}')

    @property
    def delete_memory_locs(self):
        return self._delete_memory_locs

    @delete_memory_locs.setter
    def delete_memory_locs(self, value):
        check_type(value, int)
        self._delete_memory_locs = value

    @property
    def delete_protected_groups(self):
        return self._delete_protected_groups

    @delete_protected_groups.setter
    def delete_protected_groups(self, value):
        check_type(value, int)
        self._delete_protected_groups = value

    @property
    def from_side(self):
        return self._from_side

    @from_side.setter
    def from_side(self, side):
        if not side in MIRROR_SIDES:
            raise ValueError(f'Expected a side from {MIRROR_SIDES}, got: '
                             f'{side}')
        self._from_side = side

    @property
    def ui_naming_convention_name(self):
        return self._ui_naming_convention_name

    @ui_naming_convention_name.setter
    def ui_naming_convention_name(self, naming_convention_name: str):
        check_type(naming_convention_name, str, 'naming_convention_name')
        self._ui_naming_convention_name = naming_convention_name

    @property
    def mirror_vector(self):
        return self._mirror_vector

    @mirror_vector.setter
    def mirror_vector(self, mirror_vector: Vector3):
        check_type(mirror_vector, Vector3, 'mirror_vector')
        self._mirror_vector = mirror_vector
    # endregion

    # region Public Methods
    def set_root_limb_model_index(self, index):
        self._current_root_limb_model_index = index
        LOGGER.info(f'self.current_root_limb_index: {index}')
    # endregion
