import logging

from smks_core.src.pymonk.asset import Asset

from supa.lib.py_tools.features.pymonk.controllers.model_controllers.pymonk_maya_view_controller import PymonkMayaViewController
from supa.lib.py_tools.features.pymonk.controllers.model_controllers.pymonk_model_controller import PymonkModelController
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.factories._dialog_factory import (
    DialogFactory)
from supa.lib.py_tools.features.pymonk.logging.dialog_log_handler import (
    DialogLogHandler)

from supa.lib.py_tools.features.pymonk.views.dialogs.progress_overview_dialog import ProgressOverviewDialog
from supa.lib.py_tools.features.pymonk.views.main_rigging_window import MainRiggingWindow


class _PymonkViewPropertiesControllers(PymonkModelController):
    def __init__(self, model, view):
        super().__init__()
        self._view_controller = DialogFactory(model, view)
        self._maya_controller = PymonkMayaViewController(model, view)
        self._progress_dialog = ProgressOverviewDialog('Pymonk Log', view)

        # Create the custom logging handler
        self._handler = DialogLogHandler()
        self._handler.setLevel(logging.DEBUG)
        self._handler.set_dialog(self._progress_dialog)

        # Create a logger and attach the handler
        self._log = logging.getLogger(__name__)
        self._log.setLevel(logging.DEBUG)
        self._log.addHandler(self._handler)

    # region Properties
    @property
    def view_controller(self) -> DialogFactory:
        return self._view_controller

    @property
    def maya_controller(self) -> PymonkMayaViewController:
        return self._maya_controller

    @property
    def view(self) -> MainRiggingWindow:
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
        return Asset(root_limb_models[0])

    def show_progress_dialog(self, title: str=None):
        if title:
            self.log.info(f'\n{title}')
        self.progress_dialog.show()

    def show_view(self):
        self.view_controller.show_view()
    # endregion
