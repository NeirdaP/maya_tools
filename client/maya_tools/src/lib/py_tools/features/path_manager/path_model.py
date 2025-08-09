from smks_core.src.maya import MayaViewFacade
from smks_core.src.maya import MayaSelectionOrderFacade


class PathModel:
    def __init__(self):
        self.maya_controller = MayaSelectionOrderFacade()
        self._maya_view = MayaViewFacade()
