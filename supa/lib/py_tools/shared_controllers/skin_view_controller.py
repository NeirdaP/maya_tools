from smks_core.logging import LOGGER

from smks_core.exceptions import MissingInfluencesError
from smks_core.pipe.skinning import mass_skin_restore
from smks_core.maya.rigging_controller import MayaRiggingController

from supa.lib.py_tools.features.remap_dialog.remap_influences_dialog import (
    RemapInfluencesDialog)
from supa.lib.py_tools.features.remap_dialog.remape_dialog_controller import (
    RemapDialogController)
from supa.lib.py_tools.features.remap_dialog.remape_influences_model import (
    RemapDialogModel)
from supa.lib.py_tools.qt.decorators import notify_user


class SkinViewController(MayaRiggingController):
    def __init__(self):
        super().__init__()

    @staticmethod
    def _remap_missing_influences(missing_influences):
        """
        Cast a Remap Model View Controller to help user define a remap table
        for missing skinning influences to match missing joints with existing
        joints from the scene. Then return the remap table.
        :param missing_influences: missing influences to remap
        :type missing_influences: tuple, list
        :return: dict of missing influences remap
        :rtype: dict
        """
        model = RemapDialogModel()
        dialog = RemapInfluencesDialog()
        remap_controller = RemapDialogController(model, dialog)
        dialog.set_controller(remap_controller)
        remap_controller.set_missing_influences(missing_influences)
        remap_table = None
        if remap_controller.run_dialog():
            remap_table = remap_controller.get_remap_table()
            LOGGER.info('Remapping table:')
            for original, remapped in remap_table.items():
                LOGGER.info(f'{original}    >    {remapped}')
        return remap_table

    @classmethod
    def mass_skin_import(cls, selected_skinned_items):
        try:
            super().mass_skin_import(selected_skinned_items)
        except MissingInfluencesError as e:
            cls._remap_missing_influences(e.missing_influences)


    @notify_user
    def mass_import_skin(self, **kwargs):
        """
        Import skin weights from associated Json files corresponding to all the
        selected deformable items.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        selected_deformables = self.selected_deformables
        try:
            mass_skin_restore(selected_deformables, **kwargs)
        except MissingInfluencesError as e:
            missing_influences = e.missing_influences

            remap_table = self._remap_missing_influences(missing_influences)
            if remap_table:
                mass_skin_restore(selected_deformables,
                                  remap_table=remap_table, **kwargs)
            else:
                raise e
