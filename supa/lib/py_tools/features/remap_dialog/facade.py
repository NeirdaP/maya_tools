from smks_core.src.exceptions import MissingInfluencesError
from smks_core.src.logging import LOGGER
from smks_core.src.maya.skinning_utils import import_skin_weights_on_item

from supa.lib.py_tools.features.remap_dialog.controller import (
    RemapDialogController)
from supa.lib.py_tools.features.remap_dialog.dialog import (
    RemapInfluencesDialog)
from supa.lib.py_tools.features.remap_dialog.model import RemapModel


class RemapFacade:
    def __init__(self,
                 missing_influences_error: MissingInfluencesError) -> dict:
        """
        Cast a RemapDialogController to help user define a remap table
        for missing skinning influences to match missing joints with existing
        joints from the scene through a QDialog.
        Args:
            missing_influences_error: exception instance with a
            missing_influences attribute and a message.
    
        Returns:
            Remap dict
    
        Raises:
            MissingInfluencesError: if no remap_dict can be acquired from user.
    
        """
        missing_influences = missing_influences_error.missing_influences
        model = RemapModel(missing_influences)
        view = RemapInfluencesDialog()
        self._remap_controller = RemapDialogController(model, view)

    def remap_missing_influences(self):
        return self._remap_controller.get_remap_dict_from_user()


def import_and_remap_skin_weights_on_item(skin_data_directory: str, item,
                                          ext: str):
    try:
        import_skin_weights_on_item(skin_data_directory, item, ext)
    except MissingInfluencesError as e:
        facade = RemapFacade(e)
        remap_dict = facade.remap_missing_influences()
        if not remap_dict:
            LOGGER.error(f'Expected a remap_dict for missing influences, '
                         f'got: {remap_dict}')
            return e
        import_skin_weights_on_item(skin_data_directory, item, ext,
                                    remap_dict=remap_dict)