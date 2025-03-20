from typing import Dict, Any

from qtpy.QtWidgets import QGraphicsItem

from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views import BadgeGraphNode
from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views import GraphNode
from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views import PycoeurLimbNode
from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views import SquareSelectionGraphicsView


class PickerGraphicsView(SquareSelectionGraphicsView):
    def __init__(self, scene, asset_name=None, parent=None):
        super().__init__(scene, asset_name, parent=parent)
        self.setMinimumSize(400, 400)

    def create_limb_node(self, parent: QGraphicsItem=None) -> PycoeurLimbNode:
        return PycoeurLimbNode(parent=parent)
