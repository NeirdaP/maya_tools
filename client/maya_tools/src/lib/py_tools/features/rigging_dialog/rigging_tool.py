from smks_core.src.maya.models.rigging_dialog_model import RiggingDialogModel

# Local Imports
from .rigging_dialog_controller import RiggingDialogController
from .view.maya_widget import RiggingDialogMayaWidget


class RiggingToolFacade:
    def __init__(self):
        self._model = RiggingDialogModel()
        self._view = RiggingDialogMayaWidget()
        self._controller = RiggingDialogController(self._model, self._view)

    def run(self):
        self._controller.run()
