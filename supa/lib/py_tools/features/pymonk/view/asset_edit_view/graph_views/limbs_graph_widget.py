from smks_core.logging import LOGGER
from .graph_items.badges import FkBadge, IkBadge, RibbonBadge, IkSplineBadge
from .graph_widget import GraphWidget
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.graph_node import Node
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.graph_edge import Edge


class LimbsGraphWidget(GraphWidget):

    def __init__(self, asset_name=None, *args, **kwargs):
        super(LimbsGraphWidget, self).__init__(asset_name, *args, **kwargs)
        self.add_fk = kwargs.get('add_fk')
        self.add_ik = kwargs.get('add_ik')
        self.add_ribbon = kwargs.get('add_ribbon')
        self.add_ik_spline = kwargs.get('add_ik_spline')

    def mapRectFromScene(self, *args, **kwargs):
        pass
        # return super(LimbsGraphWidget, self).mapRectFromScene(*args, **kwargs)

    def add_fk_badge(self, point):
        self.scene().addItem(FkBadge(point))

    def add_ik_badge(self, point):
        self.scene().addItem(IkBadge(point))

    def add_ribbon_badge(self, point):
        self.scene().addItem(RibbonBadge(point))

    def add_ik_spline_badge(self, point):
        self.scene().addItem(IkSplineBadge(point))

    def add_badges(self, node):
        settings = ((node.get_fk_slots, self.add_fk_badge),
                    (node.get_ik_slots, self.add_ik_badge),
                    (node.get_ribbon_slots, self.add_ribbon_badge),
                    (node.get_ik_spline_slots, self.add_ik_spline_badge))
        for get_slots_method, add_badges_method in settings:
            LOGGER.info(f'using method: {get_slots_method}...')
            slots = get_slots_method()
            LOGGER.info(f'slots: {slots}...')
            for i, slot in enumerate(slots):
                LOGGER.info(f'adding {i} badge on slot: {slot}...')
                add_badges_method(slot)

    def draw_limb(self, limb_model, limb, parent_node=None):
        """

        :param limb_model:
        :type limb_model: MayaLimbModel
        :param limb:
        :type limb: MayaLimb
        :param parent_node:
        :type parent_node: Node
        :return:
        :rtype: Node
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
        node = Node(self, label=limb.label)
        node.set_controller(self.controller)
        node.set_model(self.model)
        self.model.register_node(node, limb_model)

        node.set_position(limb.graph_position, limb.graph_offset,
                          parent_node=parent_node)
        node.set_direction(limb.graph_direction)
        node.set_controller(self.controller)
        node.set_segments(limb.segments)
        node.set_add_fk(limb.add_fk)
        node.set_add_ik(limb.add_ik)
        node.set_add_ik_spline(limb.add_ik_spline)
        node.set_add_ribbon(limb.add_ribbon)

        LOGGER.info(f'Adding badges for node with label: {limb.label}...')
        self.add_badges(node)
        self.scene().addItem(node)

        node.set_node_color(limb.color)
        if parent_node:
            self.scene().addItem(Edge(parent_node, node, limb.edge_color))
        return node
