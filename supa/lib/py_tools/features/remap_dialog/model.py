from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade


class RemapModel:
    def __init__(self, missing_influences):
        self._missing_influences = missing_influences
        self.remap_dict = {}
        self.remap_table = dict()
        self._maya_scene = MayaSceneFacade()

    @property
    def missing_influences(self) -> list:
        return self._missing_influences

    @property
    def candidates(self) -> list:
        return [_.longName() for _ in self._maya_scene.scene_joints if
                _.endswith('_skin')]
