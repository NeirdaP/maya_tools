from qtpy import QtGui, QtCore, QtWidgets
from qtpy.QtCore import QRectF, QPointF

from smks_core.logging import LOGGER, Indent
from .graph_items.graph_node_sub_parts import FkBadge, IkBadge, RibbonBadge, \
    IkSplineBadge
from .abstract_graph_widget import AbstractGraphWidget
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.graph_node import GraphNode
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.graph_edge import Edge
from .graph_items.limb_graph_node import LimbNode


class GraphWidget(AbstractGraphWidget):

    def __init__(self, asset_name=None, *args, **kwargs):
        super(GraphWidget, self).__init__(asset_name, *args, **kwargs)
        self.add_fk = kwargs.get('add_fk')
        self.add_ik = kwargs.get('add_ik')
        self.add_ribbon = kwargs.get('add_ribbon')
        self.add_ik_spline = kwargs.get('add_ik_spline')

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
        LOGGER.info(f'Adding badge using badge class: {badge_class}...')
        LOGGER.info(f'position: {position}')
        badge = badge_class(self, limb, parent=parent)
        badge.label = override_label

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

        ind = Indent(0)
        badge_classes = {'fk': FkBadge,
                         'ik': IkBadge,
                         'ribbon': RibbonBadge,
                         'ik_spline': IkSplineBadge}
        badges = []
        for sub_type, slots in node.slots.items():
            LOGGER.info(f'{ind.nt(1)}sub_type: {sub_type}')
            LOGGER.info(f'{ind.nt(2)}slots: {slots}...')
            for i, slot in enumerate(slots):
                LOGGER.info(f'{ind.nt(1)}- {i}')
                LOGGER.info(f'{ind.nt(2)}sub_type: {sub_type}')
                LOGGER.info(f'{ind.nt(2)}slot: {slot}')
                badge_class = badge_classes.get(sub_type)
                LOGGER.info(f'{ind.nt(2)}badge_class: {badge_class}')
                badge = self.add_badge(badge_class, limb, position=slot,
                                       parent=node, override_label=sub_type)
                badge.set_controller(controller)
                badge.set_model(model)
                badges.append(badge)
        return badges

    @staticmethod
    def get_abs_position(relative_position, offset=(0, 0), parent_node=None):
        """
        Get absolute position from relative position the given node at given
        position and update its edges.
        :param relative_position: x, y position
        :type relative_position:  (int, int), [int, int]
        :param offset: x, y offset
        :type offset: (int, int), [int, int]
        :param parent_node: optional parent node, if any.
        :type parent_node: QGraphicsItem
        :return: absolute position
        :rtype: (int, int), [int, int]
        """
        if relative_position == (0, 0):
            # Get absolute position
            if parent_node:
                x_offset, y_offset = offset
                abs_position = (parent_node.pos().x() + x_offset,
                                parent_node.pos().y() + y_offset)
            else:
                abs_position = offset
        else:
            abs_position = relative_position
        return abs_position

    @staticmethod
    def get_relative_position(absolute_position, offset=(0, 0),
                              parent_node=None):
        """
        Get relative position from given absolute position.
        :param absolute_position: x, y position
        :type absolute_position:  (int, int), [int, int]
        :param offset: x, y offset
        :type offset: (int, int), [int, int]
        :param parent_node: optional parent node, if any.
        :type parent_node: QGraphicsItem
        :return: absolute position
        :rtype: (int, int), [int, int]
        """
        if absolute_position == (0, 0):
            # Get relative position
            if parent_node:
                x_offset, y_offset = offset
                relative_position = (
                    absolute_position[0] - parent_node.pos().x() + x_offset,
                    absolute_position[1] - parent_node.pos().y() + y_offset)
            else:
                relative_position = offset
        else:
            relative_position = absolute_position
        return relative_position

    def draw_limb(self, limb_model, limb, edge_color, parent_node=None):
        """
        :param limb_model:
        :type limb_model: MayaLimbModel
        :param limb:
        :type limb: MayaLimb
        :param edge_color:
        :type edge_color:
        :param parent_node:
        :type parent_node: GraphNode
        :return:
        :rtype: GraphNode
        """
        assert self.controller, f'Expected self.controller, got: ' \
                                f'{self.controller}. Please set_controller ' \
                                f'first.'
        assert self.model, f'Expected self.model, got: {self.model}. Please ' \
                           f'set_model first.'
        if not limb:
            raise ValueError(f'Expected a limb, got {limb}')
        if not limb.color:
            raise ValueError(f'Expected a color, got {limb.color}')
        # Create node
        node = LimbNode(self, limb, parent=parent_node)
        node.set_controller(self.controller)
        node.set_model(self.model)
        self.model.register_node(node, limb_model)

        node.set_controller(self.controller)

        self.scene().addItem(node)
        relative_position = limb.graph_position
        # abs_position = self.get_abs_position(relative_position,
        #                                      offset=limb.graph_offset,
        #                                      parent_node=parent_node)
        # node.set_position(abs_position)
        relative_position = self.get_relative_position(
            relative_position, offset=limb.graph_offset,
            parent_node=parent_node)
        node.set_position(limb.graph_offset)

        node.set_node_color(limb.color)
        if parent_node:
            # self.scene().addItem(Edge(parent_node, node, edge_color,
            #                           parent=parent_node))
            edge = Edge(parent_node, node, edge_color, parent=parent_node)
            parent_z_value = node.zValue()
            edge.setZValue(-1)
        return node

    def drawBackground(self, painter, rect):
        LOGGER.debug('drawBackground')

        # Text.
        text_rect = QRectF(self.sceneRect().left() + 4,
                           self.sceneRect().top() + 4,
                           self.sceneRect().width() - 4,
                           self.sceneRect().height() - 4)
        message = self.tr(self.asset_name)

        font = painter.font()
        font.setBold(True)
        font.setPointSize(14)
        painter.setFont(font)
        painter.setPen(QtCore.Qt.green)
        painter.drawText(text_rect, message)

    def mapRectFromScene(self, *args, **kwargs):
        pass
        # return super(LimbsGraphWidget, self).mapRectFromScene(*args, **kwargs)
