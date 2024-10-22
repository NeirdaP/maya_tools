from pathlib import Path
from typing import Optional

from smks_core.logging import LOGGER
from smks_core.pymonk.api.limb_models import get_root_limb_models
from smks_core.pymonk.assets.maya.maya_asset import MayaAsset
from smks_core.pymonk.exceptions import PymonkException
from smks_core.python.json_tools import (get_ordered_dict_from_file,
                                         write_json_file)
from smks_core.python.ordered_dicts import (decrement_key_index,
                                            increment_key_index)


class HookConfigController(object):

    def __init__(self, view):
        super().__init__()
        self._view = view
        self._data = None
        self._limb = None

        self.file_path = Path('C:\Work\scripts\maya_tools\supa\lib\py_tools\projects\JOBS\limb_to_props.json')

    @property
    def data(self):
        if self._data is None:
            self.load_data_from_file()
        return self._data

    @property
    def limbs(self):
        return list(self.data.keys())

    @property
    def asset(self) -> Optional[MayaAsset]:
        root_limbs = get_root_limb_models(ignore_referenced=False)
        if len(root_limbs) != 1:
            raise PymonkException(f'Expected exactly 1 root limb, '
                                  f'got: {root_limbs}.')
        return MayaAsset(root_limbs[0])

    @property
    def structure_dict(self):
        return self.asset.get_structure_dict(config=False)

    @property
    def view(self):
        return self._view

    @property
    def limb(self) -> str:
        return self._limb

    def load_data_from_file(self):
        LOGGER.info(f'Getting data from file_path: {self.file_path}')
        self._data = get_ordered_dict_from_file(self.file_path)
        if self.data is None:
            raise RuntimeError('Missing data.')

    def save_data(self):
        LOGGER.info(f'Saving data to file_path: {self.file_path}')
        if self.data is None:
            raise RuntimeError('Missing data.')
        write_json_file(self.data, self.file_path)

    def set_selected_limb(self, limb: str):
        self._limb = limb

    def _select_limb(self, limb: str):
        index = self.limbs.index(limb)
        self.view.select_limb_index(index)

    def move_key_up(self):
        limb = self.limb
        self._data = increment_key_index(self.data, limb)
        self.view.update_limbs_widget()
        self._select_limb(limb)

    def move_key_down(self):
        limb = self.limb
        self._data = decrement_key_index(self.data, limb)
        self.view.update_limbs_widget()
        self._select_limb(limb)

    def run(self):
        self.view.set_controller(self)
        self.view.show()
