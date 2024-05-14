from smks_core.logging import LOGGER

from smks_core.exceptions import MissingInfluencesError
from smks_core.logging.reports import MassSkinActionReport

from smks_core.maya.rigging_controller import MayaRiggingController

from supa.lib.py_tools.features.remap_dialog.controller import (
    RemapDialogController)



class SkinViewController(MayaRiggingController):
    def __init__(self):
        super().__init__()


    @staticmethod
    def _remap_missing_influences(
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
        remap_controller = RemapDialogController(missing_influences)
        return remap_controller.get_remap_dict_from_user()

    def import_skin_weights_on_item(self, skin_data_directory: str, item,
                                    ext: str,
                                    skin_function,
                                    report: MassSkinActionReport,
                                    remap_dict=None):
        try:
            self._import_skin_weights_on_item(skin_data_directory, item, ext,
                                              skin_function, report)
        except MissingInfluencesError as e:
            _remap_dict = self._remap_missing_influences(e)
            if not _remap_dict:
                LOGGER.error(f'Expected a remap_dict for missing influences, '
                             f'got: {_remap_dict}')
                return e

            self._import_skin_weights_on_item(skin_data_directory, item,
                                              ext, skin_function, report,
                                              remap_dict=_remap_dict)
