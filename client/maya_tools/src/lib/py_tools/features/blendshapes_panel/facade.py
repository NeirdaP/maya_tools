from maya_tools.src.lib.py_tools.features.blendshapes_panel.controller import \
    BlendshapesPanelController
from maya_tools.src.lib.py_tools.features.blendshapes_panel.model import \
    BlendshapesModel
from maya_tools.src.lib.py_tools.features.blendshapes_panel.view import \
    BlendshapesPanelMayaWidget


class BlendshapesPanelFacade:
    def __init__(self):
        self._model = BlendshapesModel()
        self._view = BlendshapesPanelMayaWidget()
        self._controller = BlendshapesPanelController(self._model, self._view)

    def run(self):
        self._controller.run()