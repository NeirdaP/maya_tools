# Core
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.utils import set_items_display_type
from smks_core.src.maya.history import make_interesting
from smks_core.src.maya.core.nodes.attributes.constants import DISPLAY_TYPES
from smks_core.src.maya.core.nodes.lock_utils import lock_nodes
from smks_core.src.maya.core.nodes.transform_utils import get_all_transforms
from smks_core.src.pymel.core.nodes.selection import (get_selected_transforms,
                                            get_selected_items)

# Core - Python
from smks_core.src.qt.observer_pattern import connect_signals_to_slots

# Maya concrete
from maya_tools.src.lib.py_tools.base_mvc_pattern.controller import (
    BaseMVCController)
from maya_tools.src.lib.py_tools.features.master_key._view import (
    MasterKeyMayaWidget)
from maya_tools.src.lib.py_tools.features.master_key._model import (
    MasterKeyModel)


class MasterKeyController(BaseMVCController):
    def __init__(self, model: MasterKeyModel, view: MasterKeyMayaWidget):
        super().__init__(model, view)

        view.set_display_types(DISPLAY_TYPES)
        view.set_selected_display_type_index(0)

        signals_to_slots = {
            view.selected_display_type_index_changed:
                model.set_selected_display_type_index,
            view.set_display_type_clicked: self._set_display_type,
            view.ignore_disabled_state_changed:
                model.set_ignore_disabled_state,
            view.ignore_connected_state_changed:
                model.set_ignore_connected_state,
            view.force_locked_state_changed: model.set_force_locked_state,
            view.lock_selected_nodes_clicked: self._lock_selected_nodes,
            view.unlock_selected_nodes_clicked: self._unlock_selected_nodes,
            view.reveal_history_clicked: self._reveal_history,
        }
        connect_signals_to_slots(signals_to_slots)

        self.print_model()

    # region Properties
    @property
    def view(self) -> MasterKeyMayaWidget:
        return self._view

    @property
    def model(self) -> MasterKeyModel:
        return self._model

    @property
    def selected_transforms(self):
        return get_selected_transforms()

    @property
    def all_transforms(self):
        return get_all_transforms()

    @property
    def transforms(self):
        selected_transforms = self.selected_transforms
        if selected_transforms:
            return selected_transforms
        return self.all_transforms

    @property
    def transform_names(self):
        return [str(_) for _ in self.transforms]

    @property
    def selected_nodes(self):
        return get_selected_items()

    @property
    def selected_node_names(self):
        return [str(_) for _ in self.selected_nodes]
    # endregion

    # region Private Methods
    # @show_error_dialog
    def _set_display_type(self):
        LOGGER.info(f'self.selected_display_type_index: '
                    f'{self.model.selected_display_type_index}')
        LOGGER.info(f'self.ignore_disabled: {self.model.ignore_disabled}')
        LOGGER.info(f'self.force_locked: {self.model.force_locked}')
        LOGGER.info(f'self.ignore_connected: {self.model.ignore_connected}')
        set_items_display_type(self.transform_names,
                               value=self.model.selected_display_type_index,
                               ignore_disabled=self.model.ignore_disabled,
                               force=self.model.force_locked,
                               ignore_connected=self.model.ignore_connected)
    # @show_error_dialog
    def _lock_selected_nodes(self):
        LOGGER.info('Locking selected_nodes...')
        LOGGER.info(f'selected_node_names: {self.selected_node_names}')
        lock_nodes(self.selected_node_names, True)

    # @show_error_dialog
    def _unlock_selected_nodes(self):
        LOGGER.info('Unlocking selected_nodes...')
        LOGGER.info(f'selected_node_names: {self.selected_node_names}')
        lock_nodes(self.selected_node_names, False)

    # @show_error_dialog
    @staticmethod
    def _reveal_history():
        LOGGER.info('Revealing history...')
        make_interesting()
    # endregion
