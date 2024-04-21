from smks_core.logging import LOGGER
from .graph_items.badge_graph_nodes import FkBadge
from .graph_widget import GraphWidget
from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.guide_graph_nodes import \
    (BaseGuideGraphNode, TipGuideGraphNode, UpGuideGraphNode, SplitGuideGraphNode, )


class GuidesGraphWidget(GraphWidget):
    tab_label = 'Guides'

    def __init__(self, asset_name=None, *args, **kwargs):
        super().__init__(asset_name, *args, **kwargs)

    def draw_limb(self, limb_model, limb, edge_color, parent_node=None):
        node = super().draw_limb(limb_model, limb, edge_color,
                                 parent_node=parent_node)
        self.draw_guides(limb, parent_node=node)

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

    def draw_guides(self, limb, parent_node=None) -> list:
        if not limb:
            raise ValueError(f'Expected a limb, got {limb}')
        # if not color:
        #     raise ValueError('Expected a color, got {}'.format(color))
        # Create node

        assert self.controller, (f'Expected a controller, got: '
                                 f'{self.controller}.')
        assert self.model, f'Expected a model, got: {self.model}.'
        controller = self.controller
        model = self.model

        guide_nodes_list = []

        guides_list = limb.guides
        if not guides_list:
            return []

        base_guide = limb.base_guide
        split_guides_list = limb.split_guides
        tip_guide = limb.tip_guide
        up_guide = limb.up_guide

        guide_joints_list = limb.guide_joints
        slots = parent_node.guide_slots

        for n, (sub_type, slots) in enumerate(slots.items()):
            if sub_type == 'guides':
                settings = [(base_guide, BaseGuideGraphNode), ]
                for guide in split_guides_list:
                    settings.append((guide, SplitGuideGraphNode))
                settings.append((tip_guide, TipGuideGraphNode))
                settings.append((up_guide, UpGuideGraphNode))

                for i, (guide, guide_graph_node_class) in enumerate(settings):
                    slot = slots[i]
                    label = f'{sub_type}{i}'

                    guide_node = guide_graph_node_class(self, limb,
                                                        parent=parent_node)
                    guide_node.set_controller(controller)
                    guide_node.set_model(model)

                    guide_node.setToolTip(guide.nodeName())
                    color_name = controller.get_item_color(guide)
                    q_color = self.get_q_color(color_name)
                    guide_node.set_node_color(q_color)

                    self.scene().addItem(guide_node)
                    guide_node.set_position(slot)

                    model.register_node(guide_node, guide)

                    if parent_node:
                        guide_node.setParentItem(parent_node)

                    guide_nodes_list.append(guide_node)

        return guide_nodes_list

    def _selection_changed(self):
        self.model.set_selected_graph_nodes(self.sorted_selected_items)
        self.controller.select_guides_from_graph_nodes()
