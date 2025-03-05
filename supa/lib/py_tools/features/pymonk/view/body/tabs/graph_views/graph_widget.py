from typing import Type, List

from PySide2.QtWidgets import QGraphicsItem
from qtpy.QtCore import Signal

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute

from smks_core.src.pymonk.maya.maya_limbs.maya_limb import MayaLimb

from smks_core.src.python.maths.vectors.data_formats import Vector2D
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

    def add_badge(self, badge_class: Type[BadgeGraphNode],
                  limb_node_settings: dict,
                  position: Vector2D, parent: GraphNode=None,
                  override_label: str=None) -> BadgeGraphNode:
        """
        Cast a badge instance of given badge_class type, with given label, and
        point coordinates, with optional parent
        Args:
            badge_class: class type for new badge instance.
            limb_node_settings: Limb settings dict.
            position: badge's position.
            parent: optional parent node.
            override_label:

        Returns:
            New badge instance of specified type
        """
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

    def add_badges(self,
                   node: GraphNode,
                   limb: MayaLimb) -> List[BadgeGraphNode]:
        """
        Add badges on every slot of given node.
        Args:
            node:
            limb:

        Returns:
            new badges

        """
        # assert self.controller, f'Expected a controller, got: ' \
        #                         f'{self.controller}.'
        # assert self.model, f'Expected a model, got: {self.model}.'
        # controller = self.controller
        # model = self.model

        badge_classes = {LimbAttribute.FK: FkBadge,
                         LimbAttribute.IK: IkBadge,
                         LimbAttribute.BEND: BendBadge,
                         LimbAttribute.BEND_EXTREME: BendExtremeBadge,
                         LimbAttribute.MICRO: MicroBadge,
                         LimbAttribute.RIBBON: RibbonBadge,
                         LimbAttribute.IK_SPLINE: IkSplineBadge}
        badges = []
        for sub_type, slots in node.slots.items():
            for i, slot in enumerate(slots):
                badge_class = badge_classes.get(sub_type)
                assert badge_class, (f'Expected a badge_class from '
                                     f'sub_type: {sub_type}, got: '
                                     f'{badge_class}.')
                badge = self.add_badge(badge_class, limb, position=slot,
                                       parent=node, override_label=sub_type)
                # badge.set_controller(controller)  # deprecated
                # badge.set_model(model)  # deprecated
                badges.append(badge)
        return badges

    def create_limb_node(self, limb_node_settings: dict,
                         parent: QGraphicsItem=None) -> LimbNode:
        return LimbNode(limb_node_settings, parent=parent)

    def draw_limb(self, limb_node_settings: dict, parent_node: GraphNode=None):
        """
        Args:
            limb_node_settings:
            parent_node:

        Returns:

        """
        if not limb_node_settings:
            raise ValueError(f'Expected a limb_node_settings, got '
                             f'{limb_node_settings}')

        limb_color = limb_node_settings['color']
        if not limb_color:
            raise ValueError(f'Expected a color, got {limb_color}')

        # Create node
        # edge_color = get_edge_color(limb)
        edge_color = limb_node_settings['edge_color']

        node = self.create_limb_node(limb_node_settings, parent=parent_node)
        if not self.read_only:
            LOGGER.warning('To Fix later: node position changed signal')
            # TODO - FIX
            # node.position_changed.connect(
            #         self.handle_node_position_changed)
            # node.position_changed.connect(self.node_position_changed.emit)
            # node.set_position_callback(self.controller.store_graph_position)
        # self.model.register_node(node, limb.model)

        # self.node_added.emit(node, limb.model)  # TODO - FIX

        self.scene().addItem(node)
        node.set_position(limb_node_settings['graph_offset'])

        q_color = self.get_q_color(limb_node_settings['color'])
        node.set_node_color(q_color)
        if parent_node:
            edge = Edge(parent_node, node, edge_color, parent=parent_node)
            parent_z_value = node.zValue()
            edge.setZValue(-1)
            self.edges.add(edge)
        return node

    def set_edges_display(self, state):
        edges = self.edges
        for edge in edges:
            edge.setVisible(state)
