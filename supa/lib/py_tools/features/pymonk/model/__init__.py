from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.constants import MIRROR_SIDES
from smks_core.maya.naming_conventions.enums import SupaSide
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.python.object_types import check_type

from supa.lib.py_tools.features.pymonk.model.base_pymonk_model import (
    BasePymonkModel)
from supa.lib.py_tools.features.pymonk.model.limbs_graph_model import (
    LimbsGraphModel)
from supa.lib.py_tools.features.pymonk.model.guides_graph_model import (
    GuidesGraphModel)
from supa.lib.py_tools.features.pymonk.model.picker_graph_model import (
    PickerGraphModel)


class PymonkModel(object):
    """
    Meta Model that centralises all different models needed for the different
    Pymonk graph views.
    """

    def __init__(self):
        super().__init__()
        self._current_root_limb_model_index = 0
        self._limbs_graph_model = LimbsGraphModel()
        self._guides_graph_model = GuidesGraphModel()
        self._animation_picker_graph_model = PickerGraphModel()
        self._constraint_msh_grp = False
        self._create_fly = False
        self._delete_memory_locs = False
        self._delete_protected_groups = False
        self._from_side = SupaSide.LEFT

    @property
    def limbs(self):
        return self._limbs_graph_model

    @property
    def guides(self):
        return self._guides_graph_model

    @property
    def controllers(self):
        return self._animation_picker_graph_model

    @property
    def sub_models(self):
        return [self.limbs, self.guides, self.controllers]

    @property
    def positions_to_update(self):
        _positions_to_update = []
        for model in self.sub_models:
            _positions_to_update.extend(model.positions_to_update)
        return _positions_to_update

    def clear_positions_to_update(self):
        for model in self.sub_models:
            model.clear_positions_to_update()

    @property
    def sizes_to_update(self):
        _sizes_to_update = []
        for model in self.sub_models:
            _sizes_to_update.extend(model.sizes_to_update)
        return _sizes_to_update

    def clear_sizes_to_update(self):
        for model in self.sub_models:
            model.clear_sizes_to_update()

    @property
    # @measure_elapsed_time
    def current_root_limb_model_index(self):
        """
        Returns:
            stored index for the current root limb models.
        """
        return self._current_root_limb_model_index

    @property
    def constraint_msh_grp(self):
        return self._constraint_msh_grp

    @constraint_msh_grp.setter
    def constraint_msh_grp(self, value):
        check_type(value, int)
        self._constraint_msh_grp = value

    @property
    def create_fly(self):
        return self._create_fly

    @create_fly.setter
    def create_fly(self, value):
        check_type(value, int)
        self._create_fly = value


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

    def set_root_limb_model_index(self, index):
        self._current_root_limb_model_index = index
        LOGGER.info(f'self.current_root_limb_index: {index}')
