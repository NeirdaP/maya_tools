from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.facades.maya_selection_order_facade import (
    MayaSelectionOrderFacade)


class PathModel:
    def __init__(self):
        self.maya_controller = MayaSelectionOrderFacade()
        self._maya_view = MayaViewFacade()
