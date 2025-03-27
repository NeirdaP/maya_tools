from smks_core.src.logging import LOGGER

from smks_core.src.python.dicts import print_dict

from supa.lib.py_tools.features.remap_dialog.dialog import (
    RemapInfluencesDialog)
from supa.lib.py_tools.features.remap_dialog.model import RemapModel
from supa.lib.py_tools.features.remap_dialog.utils import remap_dict_is_valid


class RemapDialogController:
    def __init__(self, model: RemapModel, view: RemapInfluencesDialog):
        super().__init__()
        self._view = view
        self._model = model
        # self.view.set_controller(self)

    def get_remap_dict_from_user(self) -> dict:
        """
        Display the RemapDialog for user to define a remap dict.
        Returns:
            remap_dict
        """
        LOGGER.info('Getting remap_dict from user...')
        self._view.update_missing_influences_widget(
                self._model.missing_influences, self._model.candidates)
        LOGGER.info(f'opening view: {self._view}...')
        result = self._view.exec_()
        print(f'result: {result}')
        if result:
            print("User clicked Ok")  # Do something with the accepted state
            remap_dict = self._view.get_remap_dict()
            print_dict(remap_dict, 'remap_dict', separator='>')

            remap_dict_is_valid(remap_dict, self._model.missing_influences)

            return remap_dict
        else:
            print("User clicked Cancel")  # Do something with the rejected state
