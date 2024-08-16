import logging

from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import \
    ExtendedMayaLimb
from smks_core.pymonk.assets.maya.maya_asset import MayaAsset

from supa.lib.py_tools.features.pymonk.controller.pymonk_maya_view_controller\
    import PymonkMayaViewController
from supa.lib.py_tools.features.pymonk.controller.pymonk_model_controller\
    import PymonkModelController
from supa.lib.py_tools.features.pymonk.controller._view_controller import (
    ViewController)
from supa.lib.py_tools.features.pymonk.logging.dialog_log_handler import (
    DialogLogHandler)
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)
from supa.lib.py_tools.features.pymonk.view.dialogs.progress_overview_dialog\
    import ProgressOverviewDialog


class _PymonkViewPropertiesControllers(PymonkModelController):
    def __init__(self, model, view):
        super().__init__(model)
        self._view_controller = ViewController(view)
        self._maya_controller = PymonkMayaViewController(model, view)
        self._progress_dialog = ProgressOverviewDialog('Pymonk Log',
                                                       view)

        # Create the custom logging handler
        self._handler = DialogLogHandler()
        self._handler.setLevel(logging.DEBUG)
        self._handler.set_dialog(self._progress_dialog)

        # Create a logger and attach the handler
        self._log = logging.getLogger(__name__)
        self._log.setLevel(logging.DEBUG)
        self._log.addHandler(self._handler)

    @property
    def view_controller(self):
        return self._view_controller

    @property
    def view(self):
        return self.view_controller.view

    @property
    def handler(self):
        return self._handler

    @property
    def log(self):
        return self._log

    @property
    def progress_dialog(self) -> ProgressOverviewDialog:
        return self._progress_dialog

    def show_progress_dialog(self, title: str):
        # self._progress_dialog = ProgressOverviewDialog(title, self.view)
        # self.progress_dialog.setWindowTitle(title)
        self.log.info(f'\n{title}')
        self.progress_dialog.show()


    @property
    def current_model(self):
        graph = self.view.current_graph
        return graph.model

    @property
    def current_asset(self):
        root_limb_models = self.root_limb_models
        assert len(root_limb_models) == 1, (
            f'Expected only one root_limb_model, got: {root_limb_models}.')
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
