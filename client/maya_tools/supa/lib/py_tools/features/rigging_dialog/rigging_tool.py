from maya_tools.supa.lib.py_tools.features.rigging_dialog.controller.\
    rigging_dialog_controller import RiggingDialogController
from maya_tools.supa.lib.py_tools.features.rigging_dialog.model.rigging_dialog_model\
    import RiggingDialogModel
from maya_tools.supa.lib.py_tools.features.rigging_dialog.view.rigging_maya_widget import (
    RiggingMayaWidget)


class RiggingToolFacade:
    def __init__(self):
        self._model = RiggingDialogModel()
        self._view = RiggingMayaWidget()
        self._controller = RiggingDialogController(self._model, self._view)

    def run(self):
        self._controller.run()
