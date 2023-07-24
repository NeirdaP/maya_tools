from smks_core.logging import LOGGER

from .graph_widget import GraphWidget
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.guide_graph_node import GuideNode


class GuidesGraphWidget(GraphWidget):
    tab_label = 'Guides'

    def __init__(self, asset_name=None, *args, **kwargs):
        super(GuidesGraphWidget, self).__init__(asset_name, *args, **kwargs)

    def draw_limb(self, limb_model, limb, edge_color, parent_node=None):
        node = super(GuidesGraphWidget, self).draw_limb(limb_model, limb,
                                                        edge_color,
                                                        parent_node=parent_node)
        color = limb.color
        for sub_type, guides in node.slots.items():
            for i, guide in enumerate(guides):
                label = f'{sub_type}{i}'
                LOGGER.info(f'guide: {guide}')
                # tooltip = guide.nodeName()
                self.draw_guides(limb, color, parent_node=node)

    # def draw_limb(self, limb_model, limb, edge_color, parent_node=None):
    #     label = limb.label
    #     color = limb.color
    #     if not label:
    #         raise ValueError('Expected a label, got {}'.format(label))
    #     if not color:
    #         raise ValueError('Expected a color, got {}'.format(color))
    #     # Create node
    #     node = LimbNode(self, label=label)
    #     node.set_controller(self.controller)
    #     node.set_model(self.model)
    #     self.scene().addItem(node)
    #
    #     node.set_node_color(color)
    #     if parent_node:
    #         self.scene().addItem(Edge(parent_node, node, edge_color))
    #     return node
    #
    def draw_guides(self, limb, color, parent_node=None):
        if not limb:
            raise ValueError('Expected a limb, got {}'.format(limb))
        if not color:
            raise ValueError('Expected a color, got {}'.format(color))
        # Create node

        node = GuideNode(self, limb)
        LOGGER.info(f'{node} (type: {type(node)})')
        node.set_controller(self.controller)
        node.set_model(self.model)
        self.scene().addItem(node)

        node.set_node_color(color)
        if parent_node:
            node.setParentItem(parent_node)
        return node
