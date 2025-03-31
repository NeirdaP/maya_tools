from smks_core.src.logging import LOGGER
from smks_core.src.maya.naming_conventions.sides import MIRROR_SIDES
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.object_types import check_type

from supa.lib.py_tools.features.pymonk.models.read_only_model import (
    PymonkReadOnlyModel)


class PymonkEditableModel(PymonkReadOnlyModel):

    # region Public Methods
    def set_root_limb_model_index(self, index):
        self._current_root_limb_model_index = index
        LOGGER.info(f'self.current_root_limb_index: {index}')

    def set_constraint_msh_grp(self, value):
        check_type(value, int, 'constraint_msh_grp value')
        self._constraint_msh_grp = value

    def set_create_fly(self, value):
        check_type(value, int, 'create_fly value')
        self._create_fly = value
        LOGGER.info(f'self.create_fly: {self.create_fly}')

    def set_create_cog(self, value):
        check_type(value, int, 'create_cog value')
        self._create_cog = value
        LOGGER.info(f'self.create_cog: {self.create_cog}')

    def set_delete_memory_locs(self, value):
        check_type(value, int, 'value')
        self._delete_memory_locs = value

    def set_delete_protected_groups(self, value):
        check_type(value, int, 'value')
        self._delete_protected_groups = value

    def set_from_side(self, side):
        if not side in MIRROR_SIDES:
            raise ValueError(f'Expected a side from {MIRROR_SIDES}, got: '
                             f'{side}')
        self._from_side = side

    def set_ui_naming_convention_name(self, naming_convention_name: str):
        check_type(naming_convention_name, str, 'naming_convention_name')
        self._ui_naming_convention_name = naming_convention_name

    def set_mirror_vector(self, mirror_vector: Vector3):
        check_type(mirror_vector, Vector3, 'mirror_vector')
        self._mirror_vector = mirror_vector
    # endregion
