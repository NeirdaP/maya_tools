from smks_core.src.maya.maya_scene_mixin import MayaSceneMixin

from supa.lib.py_tools.abstract_mvc_package.controllers.base_mvc_controller \
    import BaseMVCController


class MayaMVCController(MayaSceneMixin, BaseMVCController):
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """
    def __init__(self, model=None, view=None):
        super().__init__(model, view)
