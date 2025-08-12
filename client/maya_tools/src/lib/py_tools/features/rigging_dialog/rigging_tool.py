from maya_tools.src.lib.py_tools.features.rigging_dialog.controller.\
    rigging_dialog_controller import RiggingDialogController
from maya_tools.src.lib.py_tools.features.rigging_dialog.model.rigging_dialog_model\
    import RiggingDialogModel
from maya_tools.src.lib.py_tools.features.rigging_dialog.view.rigging_panel_maya_widget import (
    RiggingPanelMayaWidget)


class RiggingToolFacade:
    def __init__(self):
        self._model = RiggingDialogModel()
        self._view = RiggingPanelMayaWidget()
        self._controller = RiggingDialogController(self._model, self._view)

    def run(self):
        self._controller.run()
