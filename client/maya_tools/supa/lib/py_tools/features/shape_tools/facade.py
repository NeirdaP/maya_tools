from maya_tools.supa.lib.py_tools.features.shape_tools.shape_tools_model import (
    ShapeToolsModel)
from maya_tools.supa.lib.py_tools.features.shape_tools.shape_tools_widget import (
    ShapeToolsWidget)
from maya_tools.supa.lib.py_tools.features.shape_tools.shape_tools_controller import (
    ShapeToolsController)


class ShapeToolFacade:
    def __init__(self):
        self._model = ShapeToolsModel()
        self._view = ShapeToolsWidget()
        self._controller = ShapeToolsController(model=self._model,
                                                view=self._view)

    def run(self):
        self._controller.run()
