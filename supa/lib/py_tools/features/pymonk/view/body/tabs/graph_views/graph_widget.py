from typing import List

from qtpy.QtWidgets import QGraphicsItem

from smks_core.src.pymonk.exceptions import PymonkException
from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.src.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.maya.maya_limbs.maya_limb_attribute_tools import (
    get_edge_color)
from smks_core.src.python.maths.data_formats import Vector2D
from supa.lib.py_tools.qt.utils import get_relative_position

from .graph_items.badge_graph_nodes import (FkBadge, IkBadge, BendBadge,
                                            RibbonBadge, IkSplineBadge,
                                            MicroBadge, BendExtremeBadge, )
from .abstract_graph_widget import AbstractGraphWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.graph_edge import Edge
from .graph_items.graph_node import GraphNode
from .graph_items.limb_graph_nodes import LimbNode


class GraphWidget(AbstractGraphWidget):

    def __init__(self, asset_name=None, *args, **kwargs):
        super().__init__(asset_name, *args, **kwargs)

        self._edges = set()
        self.limb_node_class = LimbNode

    @property
    def edges(self):
        return self._edges
        # return [_ for _ in self.scene().items() if isinstance(_, Edge)]

    def add_badge(self, badge_class, limb, position, parent=None,
                  override_label=''):
        """
        Cast a badge instance of given badge_class type, with given label, and
        point coordinates, with optional parent
        :param badge_class: class type for new badge instance.
        :type badge_class: FkBadge, IkBadge, RibbonBadge, IkSplineBadge
        :param limb: Limb instance.
        :type limb: Limb
        :param position: badge's position.
        :type position: (int, int), [int, int]
        :param parent: optional parent node.
        :type parent: GraphNode
        :param override_label:
        :type override_label: str
        :return: new badge instance of specified type
        :rtype: FkBadge, IkBadge, RibbonBadge, IkSplineBadge
        """
        assert badge_class, f'Expected a badge_class, got: {badge_class}'
        badge = badge_class(self, limb, parent=parent)
        badge.label = override_label

        q_color = self.get_q_color(limb.color)
        badge.set_node_color(q_color)

        self.scene().addItem(badge)
        badge.set_position(position)
        return badge

    def add_badges(self, node, limb):
        """
        Add badges on every slot of given node.
        :param node:
        :type node: GraphNode
        :param limb:
        :type limb: Limb
        :return: new badges
        :rtype: list
        """
        assert self.controller, f'Expected a controller, got: ' \
                                f'{self.controller}.'
        assert self.model, f'Expected a model, got: {self.model}.'
        controller = self.controller
        model = self.model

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
                badge.set_controller(controller)
                badge.set_model(model)
                badges.append(badge)
        return badges

    def draw_limb(self, limb: MayaLimb,
                  parent_node: GraphNode=None) -> GraphNode:
        """
        Args:
            limb:
            parent_node:

        Returns:

        """
        if not self.controller:
            raise PymonkException(f'Expected self.controller, got: '
                                  f'{self.controller}. Please set_controller '
                                  f'first.')
        if not self.model:
            raise PymonkException(f'Expected self.model, got: {self.model}. '
                                  f'Please set_model first.')
        if not limb:
            raise ValueError(f'Expected a limb, got {limb}')
        if not limb.color:
            raise ValueError(f'Expected a color, got {limb.color}')

        # Create node
        edge_color = get_edge_color(limb)

        node = self.limb_node_class(self, limb, parent=parent_node)
        node.set_controller(self.controller)
        if not self.read_only:
            node.set_position_callback(self.controller.store_graph_position)
        node.set_model(self.model)
        self.model.register_node(node, limb.model)

        node.set_controller(self.controller)

        self.scene().addItem(node)
        relative_position = limb.graph_position
        # abs_position = self.get_abs_position(relative_position,
        #                                      offset=limb.graph_offset,
        #                                      parent_node=parent_node)
        # node.set_position(abs_position)
        relative_position = get_relative_position(relative_position,
                                                  offset=limb.graph_offset,
                                                  parent_node=parent_node)
        node.set_position(limb.graph_offset)

        q_color = self.get_q_color(limb.color)
        node.set_node_color(q_color)
        if parent_node:
            # self.scene().addItem(Edge(parent_node, node, edge_color,
            #                           parent=parent_node))
            edge = Edge(parent_node, node, edge_color, parent=parent_node)
            parent_z_value = node.zValue()
            edge.setZValue(-1)
            self.edges.add(edge)
        return node

    def set_edges_display(self, state):
        edges = self.edges
        for edge in edges:
            edge.setVisible(state)

