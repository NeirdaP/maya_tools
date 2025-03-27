from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.models.scene_model import MayaSceneModel


class PathModel:
    def __init__(self):
        self.maya_controller = MayaSceneModel()
        self._maya_view = MayaViewFacade()
