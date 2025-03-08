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
    square_selection_graph_widget import SquareSelectionGraphWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    anim_graph_nodes import (FkAnim, IkAnim, BendAnim, MicroAnim,
                             BendExtremeAnim)


class PickerGraphWidget(SquareSelectionGraphWidget):
    def __init__(self, scene, asset_name=None, parent=None):
        super().__init__(scene, asset_name, parent=parent)
        self.setMinimumSize(400, 400)

    def create_limb_node(self, parent: QGraphicsItem=None) -> PycoeurLimbNode:
        return PycoeurLimbNode(parent=parent)

    # def draw_controllers(self, label, color, parent_node=None):
    #     if not label:
    #         raise ValueError(f'Expected a label, got {label}')
    #     if not color:
    #         raise ValueError(f'Expected a color, got {color}')
    #     # Create node
    #     node = ControllerNode(self, label=label)
    #     node.set_controller(self.controller)
    #     node.set_model(self.models)
    #     self.scene().addItem(node)
    #
    #     node.set_node_color(color)
    #     if parent_node:
    #         node.setParentItem(parent_node)
    #     return node
