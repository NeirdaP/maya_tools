from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.constants import DISPLAY_TYPES
from smks_core.src.maya.nodes.attributes.enums import DisplayType
from smks_core.src.python.object_types import check_type


class MasterKeyModel:
    def __init__(self):
        self._display_type = False
        self._selected_display_type_index: int = 0
        self._ignore_disabled: bool = False
        self._ignore_connected: bool = False
        self._force_locked: bool = False

    # region Properties
    @property
    def selected_display_type_index(self):
        return self._selected_display_type_index

    @property
    def display_type(self):
        return list(DisplayType.names())[self.selected_display_type_index]

    @property
    def ignore_disabled(self):
        return self._ignore_disabled

    @property
    def ignore_connected(self):
        return self._ignore_connected

    @property
    def force_locked(self):
        return self._force_locked
    # endregion

    # region Public Methods
    def set_selected_display_type_index(self, index: int):
        LOGGER.info(f'Setting selected_display_type: {index}')
        check_type(index, int, 'index')
        self._selected_display_type_index = index

    def set_ignore_disabled_state(self, state: bool):
        LOGGER.info(f'Setting ignore_disabled_state: {state}')
        check_type(state, bool, 'state')
        self._ignore_disabled = state

    def set_ignore_connected_state(self, state: bool):
        LOGGER.info(f'Setting ignore_locked_state: {state}')

        check_type(state, bool, 'state')
        self._ignore_connected = state

    def set_force_locked_state(self, state: bool):
        LOGGER.info(f'Setting force_locked_state: {state}')

        check_type(state, bool, 'state')
        self._force_locked = state
    # endregion
