import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.maya.rigging_controller import MayaRiggingController


class RemapDialogController(MayaRiggingController):
    def __init__(self, model, view):
        super().__init__()
        self._model = model
        self._view = view
        # self.view.set_controller(self)

    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    def set_missing_influences(self, missing_influences):
        """
        Update the model with given missing influences and then ask the view to
        update the missing influences list.
        :param missing_influences:
        :type missing_influences:
        :return:
        :rtype:
        """
        self.view.update_missing_influences(missing_influences,
                                            self.scene_joints)

    def get_remap_table(self):
        """
        :return: remapped influences dict.
        :rtype: dict
        """
        return self.view.get_remape_table()

    def run_dialog(self):
        """
        Set self as view's controller, and then exec it as a dialog.
        :return: result from view.exec_()
        :rtype: int
        """
        result = self.view.show()
        # result = self.view.exec_()
        self.view.completer.popup().show()
        return result

    def check_remapped_influence(self, item):
        LOGGER.info(f'signal: {item}')
        index = self.model.remapped_influence_items.index(item)
        LOGGER.info(f'index: {index}')
        text = item.text()
        LOGGER.info(f'text: {text}')
        if pm.objExists(text):
            LOGGER.info('green')

    def change_remapped_influence(self, item):
        LOGGER.info(f'signal: {item}')
        index = self.model.remapped_influence_items.index(item)
        LOGGER.info(f'index: {index}')
