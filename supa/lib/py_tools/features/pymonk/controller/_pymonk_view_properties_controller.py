from smks_core.pymonk.assets.maya_asset import MayaAsset
from supa.lib.py_tools.features.pymonk.controller._job_manager import \
    JobManager
from supa.lib.py_tools.features.pymonk.controller.pymonk_maya_view_controller\
    import PymonkMayaViewController
from supa.lib.py_tools.features.pymonk.controller.pymonk_model_controller\
    import PymonkModelController
from supa.lib.py_tools.features.pymonk.controller._view_controller import (
    ViewController)
from supa.lib.py_tools.features.pymonk.view.dialogs.progress_dialog import (
    ProgressDialog)
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)


class _PymonkViewPropertiesControllers(PymonkModelController):
    
    def __init__(self, model, view):
        super().__init__(model)
        self._view_controller = ViewController(view)
        self._job = JobManager(self.view)
        self._maya_controller = PymonkMayaViewController(model, view)

    @property
    def view_controller(self):
        return self._view_controller

    @property
    def view(self):
        return self.view_controller.view

    @property
    def job(self):
        return self._job

    @property
    def current_model(self):
        graph = self.view.current_graph
        return graph.model

    @property
    def current_asset(self):
        root_limb_models = self.root_limb_models
        assert len(root_limb_models) == 1, ('Expected only one root_limb_model,'
                                            f' got: {root_limb_models}.')
        if not root_limb_models:
            return None
        return MayaAsset(root_limb_models[0])

    @staticmethod
    def _get_user_confirm(message):
        """
        Display a confirm dialog including the given text message.
        :param message:
        :type message:
        :return: user choice
        :rtype: int
        """
        assert isinstance(message, str), (f'Expected a message of type str, '
                                          f'got: {type(message)}')
        dialog = ConfirmDialog(message)
        return dialog.exec_()

    def set_controller(self):
        self.view.set_controller(self)

    def show_view(self, *args, **kwargs):
        self.view_controller.show_view(*args, **kwargs)
