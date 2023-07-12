from smks_core.shared_controllers.maya_rigging_controller import \
    MayaRiggingController


class RemapDialogController(MayaRiggingController):
    def __init__(self, model, view):
        super(RemapDialogController, self).__init__()
        self._model = model
        self._view = view
        self.view.set_controller(self)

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
        assert isinstance(missing_influences, (tuple, list)), \
            f'Expected a tuple or list, got: {type(missing_influences)}'
        self.model.missing_influences = missing_influences
        self.model.scene_joints = self.scene_joints
        self.view.update_missing_influences()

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
        result = self.view.exec_()
        self.view.completer.popup().show()
        return result
