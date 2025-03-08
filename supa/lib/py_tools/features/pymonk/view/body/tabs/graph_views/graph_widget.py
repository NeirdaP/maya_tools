from typing import Type

from qtpy.QtCore import QRect
from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtCore import Signal

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute

from smks_core.src.python.maths.vectors.data_formats import Vector2
from smks_core.src.python.object_types import check_type

from .graph_items.badge_graph_nodes import (FkBadge, IkBadge, BendBadge,
                                            RibbonBadge, IkSplineBadge,
                                            MicroBadge, BendExtremeBadge,
                                            BadgeGraphNode, )
from .abstract_graph_widget import AbstractGraphWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    graph_edge import Edge
from .graph_items.graph_node import GraphNode
from .graph_items.limb_graph_nodes import LimbNode



class GraphWidget(AbstractGraphWidget):
    # node_added = Signal(QGraphicsItem, MayaLimbModel)

    def __init__(self, scene, asset_name=None, parent=None):
        super().__init__(scene, asset_name, parent=parent)
        self._edges = set()

    @property
    def edges(self):
        return self._edges

    def create_limb_node(self, parent: QGraphicsItem=None) -> LimbNode:
        # Create
        node = LimbNode(parent=parent)
        self.scene().addItem(node)

        if not self.read_only:
            LOGGER.warning(
                'To Fix later: node position changed signal')  # TODO - FIX
            # node.position_changed.connect(
            #         self.handle_node_position_changed)
            # node.position_changed.connect(self.node_position_changed.emit)
            # node.set_position_callback(self.controller.store_graph_position)
            # self.node_added.emit(node, limb.model)  # TODO - FIX

        return node

    def draw_edge(self, parent, child, color):
        edge = Edge(parent, child, color)
        parent_z_value = child.zValue()
        edge.setZValue(-1)
        self.edges.add(edge)

    def set_edges_display(self, state):
        edges = self.edges
        for edge in edges:
            edge.setVisible(state)

    def add_badge(self, badge_type: Type[BadgeGraphNode],
                  parent: GraphNode=None) -> BadgeGraphNode:
        """
        Cast a badge instance of given badge_class type, with given label, and
        point coordinates, with optional parent
        Args:
            badge_type: BadgeGraphNode type.
            parent: optional parent node.

        Returns:
            New badge instance of specified type
        """
        badge = badge_type(parent=parent)
        self.scene().addItem(badge)
        return badge
