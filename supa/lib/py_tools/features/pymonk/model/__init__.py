from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.utils.python.decorators import measure_elapsed_time

from supa.lib.py_tools.features.pymonk.model.base_pymonk_model import \
    BasePymonkModel
from supa.lib.py_tools.features.pymonk.model.limbs_graph_model import \
    LimbsGraphModel
from supa.lib.py_tools.features.pymonk.model.guides_graph_model import \
    GuidesGraphModel
from supa.lib.py_tools.features.pymonk.model.picker_graph_model import \
    PickerGraphModel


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
        self._memory_locs = False
        self._protected_groups = True
        self._from_side = PymonkEnum.LEFT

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
        integer property stored through a private attribute in the PymonkModel.
        :return: stored index for the current root limb model
        """
        return self._current_root_limb_model_index

    @property
    def constraint_msh_grp(self):
        return self._constraint_msh_grp

    @constraint_msh_grp.setter
    def constraint_msh_grp(self, value):
        assert isinstance(value, int), ('Expected a value of type bool, got: '
                                        f'{value} (type: {type(value)}).')
        self._constraint_msh_grp = value

    @property
    def create_fly(self):
        return self._create_fly

    @create_fly.setter
    def create_fly(self, value):
        assert isinstance(value, int), ('Expected a value of type bool, got: '
            f'{value} (type: {type(value)}).')
        self._create_fly = value


    @property
    def memory_locs(self):
        return self._memory_locs

    @memory_locs.setter
    def memory_locs(self, value):
        assert isinstance(value, int), ('Expected a value of type bool, got: '
                                        f'{value} (type: {type(value)}).')
        self._memory_locs = value

    @property
    def protected_groups(self):
        return self._protected_groups

    @protected_groups.setter
    def protected_groups(self, value):
        assert isinstance(value, int), ('Expected a value of type bool, got: '
                                        f'{value} (type: {type(value)}).')
        self._protected_groups = value

    @property
    def from_side(self):
        return self._from_side

    @from_side.setter
    def from_side(self, side):
        assert side in PymonkEnum.MIRROR_SIDES, (f'Expected a side from '
                                                 f'{PymonkEnum.MIRROR_SIDES}, '
                                                 f'got: {side}')
        self._from_side = side

    def set_root_limb_model_index(self, index):
        self._current_root_limb_model_index = index
        LOGGER.info(f'self.current_root_limb_index: {index}')
