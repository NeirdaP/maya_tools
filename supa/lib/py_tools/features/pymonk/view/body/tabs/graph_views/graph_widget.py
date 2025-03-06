from PySide2.QtWidgets import QGraphicsItem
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

    def __init__(self, asset_name=None, parent=None):
        super().__init__(asset_name, parent=parent)
        self._edges = set()

    @property
    def edges(self):
        return self._edges

    def create_limb_node(self, limb_node_settings: dict,
                         parent: QGraphicsItem=None) -> LimbNode:
        # Create
        node = LimbNode(limb_node_settings, parent=parent)
        self.scene().addItem(node)

        if not self.read_only:
            LOGGER.warning(
                'To Fix later: node position changed signal')  # TODO - FIX
            # node.position_changed.connect(
            #         self.handle_node_position_changed)
            # node.position_changed.connect(self.node_position_changed.emit)
            # node.set_position_callback(self.controller.store_graph_position)
            # self.node_added.emit(node, limb.model)  # TODO - FIX

        # Position
        node.set_position(limb_node_settings['graph_offset'])

        # Color
        q_color = self.get_q_color(limb_node_settings['color'])
        node.set_node_color(q_color)

        # Parent
        if parent:
            edge_color = limb_node_settings['edge_color']
            edge = Edge(parent, node, edge_color, parent=parent)
            parent_z_value = node.zValue()
            edge.setZValue(-1)
            self.edges.add(edge)

        return node

    def set_edges_display(self, state):
        edges = self.edges
        for edge in edges:
            edge.setVisible(state)

    def add_badge(self, sub_type: LimbAttribute,
                  limb_node_settings: dict,
                  position: Vector2, parent: GraphNode=None,
                  override_label: str=None) -> BadgeGraphNode:
        """
        Cast a badge instance of given badge_class type, with given label, and
        point coordinates, with optional parent
        Args:
            sub_type: LimbAttribute instance.
            limb_node_settings: Limb settings dict.
            position: badge's position.
            parent: optional parent node.
            override_label:

        Returns:
            New badge instance of specified type
        """
        badge_classes = {LimbAttribute.FK: FkBadge,
                         LimbAttribute.IK: IkBadge,
                         LimbAttribute.BEND: BendBadge,
                         LimbAttribute.BEND_EXTREME: BendExtremeBadge,
                         LimbAttribute.MICRO: MicroBadge,
                         LimbAttribute.RIBBON: RibbonBadge,
                         LimbAttribute.IK_SPLINE: IkSplineBadge}
        badge_class = badge_classes.get(sub_type)
        if not badge_class in (FkBadge, IkBadge, BendBadge, RibbonBadge,
                               BendExtremeBadge, MicroBadge, IkSplineBadge):
            raise TypeError(f'Expected a badge type, got: {badge_class}')
        badge = badge_class(limb_node_settings, parent=parent)
        check_type(badge, BadgeGraphNode, 'badge_class')

        if override_label:
            badge.label = override_label

        q_color = self.get_q_color(limb_node_settings['color'] )
        badge.set_node_color(q_color)

        self.scene().addItem(badge)
        badge.set_position(position)
        return badge
