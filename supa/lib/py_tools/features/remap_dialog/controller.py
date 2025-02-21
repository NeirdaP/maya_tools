from smks_core.src.logging import LOGGER, SPACE

from smks_core.src.maya.controllers.rigging_controller import MayaRiggingController
from smks_core.src.python.dicts import print_dict

from supa.lib.py_tools.features.remap_dialog.dialog import (
    RemapInfluencesDialog)


class RemapDialogController(MayaRiggingController):
    def __init__(self, missing_influences: list):
        super().__init__()
        self._missing_influences = missing_influences
        self._view: RemapInfluencesDialog = RemapInfluencesDialog()
        self.view.set_controller(self)

    @property
    def view(self) -> RemapInfluencesDialog:
        return self._view

    @property
    def candidates(self) -> list:
        return [_.longName() for _ in self.scene_joints if _.endswith('_skin')]

    @property
    def missing_influences(self) -> list:
        return self._missing_influences

    @staticmethod
    def remap_dict_is_valid(remap_dict, missing_influences):
        LOGGER.info('Checking if remap_dict is valid...')
        result = all([_ in remap_dict.keys() for _ in missing_influences])
        LOGGER.info(f'{SPACE}result: {result}')

    def get_remap_dict_from_user(self) -> dict:
        """
        Display the RemapDialog for user to define a remap dict.
        :return: result from view.exec_()
        :rtype: int
        """
        LOGGER.info('Getting remap_dict from user...')
        self.view.update_missing_influences_widget(self.missing_influences,
                                                   self.candidates)
        LOGGER.info(f'opening view: {self.view}...')
        result = self.view.exec_()
        print(f'result: {result}')
        if result:
            print("User clicked Ok")  # Do something with the accepted state
            remap_dict = self.view.get_remap_dict()
            print_dict(remap_dict, 'remap_dict', separator='>')

            self.remap_dict_is_valid(remap_dict, self.missing_influences)

            return remap_dict
        else:
            print(
                "User clicked Cancel")  # Do something with the rejected state
