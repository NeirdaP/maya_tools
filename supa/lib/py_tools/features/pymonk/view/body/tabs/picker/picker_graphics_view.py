from typing import Dict, Any

from qtpy.QtWidgets import QGraphicsItem

from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    badge_graph_nodes import BadgeGraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    graph_node import GraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    limb_graph_nodes import PycoeurLimbNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.\
    square_selection_graphics_view import SquareSelectionGraphicsView
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    anim_graph_nodes import (FkAnim, IkAnim, BendAnim, MicroAnim,
                             BendExtremeAnim)


class PickerGraphicsView(SquareSelectionGraphicsView):
    def __init__(self, scene, asset_name=None, parent=None):
        super().__init__(scene, asset_name, parent=parent)
        self.setMinimumSize(400, 400)

    def create_limb_node(self, parent: QGraphicsItem=None) -> PycoeurLimbNode:
        return PycoeurLimbNode(parent=parent)
