from smks_core.logging import LOGGER
from .graph_items.badge_graph_nodes import FkBadge
from .graph_widget import GraphWidget
from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.guide_graph_nodes import \
    (BaseGuide, TipGuide, UpGuide, SplitGuide, )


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
            raise ValueError('Expected a limb, got {}'.format(limb))
        # if not color:
        #     raise ValueError('Expected a color, got {}'.format(color))
        # Create node

        assert self.controller, (f'Expected a controller, got: '
                                 f'{self.controller}.')
        assert self.model, f'Expected a model, got: {self.model}.'
        controller = self.controller
        model = self.model

        color = limb.color

        guide_nodes = []

        guides = limb.guides
        if not guides:
            return
        guide_joints = limb.guide_joints
        slots = parent_node.guide_slots
        LOGGER.info(f'slots: {slots}')

        # all_guides = (guides, guide_joints)

        for n, (sub_type, slots) in enumerate(slots.items()):
            # sub_guides = all_guides[n]
            if sub_type == 'guides':
                LOGGER.info(f'sub_type {sub_type}, slots: {slots}')
                settings = [(limb.base_guide, BaseGuide), ]
                for guide in limb.split_guides:
                    settings.append((guide, SplitGuide))
                settings.append((limb.tip_guide, TipGuide))
                settings.append((limb.up_guide, UpGuide))

                for i, (guide, guide_node_type) in enumerate(settings):
                    slot = slots[i]
                    label = f'{sub_type}{i}'

                    LOGGER.info(f'Drawing guide_node (guide: {guide}, '
                                f'parent_node: {parent_node}).')
                    guide_node = guide_node_type(self, limb,
                                                 parent=parent_node)
                    guide_node.set_controller(self.controller)
                    guide_node.set_model(self.model)

                    guide_node.setToolTip(guide.nodeName())
                    color_name = self.controller.get_item_color(guide)
                    q_color = self.get_q_color(color_name)
                    guide_node.set_node_color(q_color)

                    self.scene().addItem(guide_node)
                    guide_node.set_position(slot)

                    model.register_node(guide_node, guide)

                    if parent_node:
                        guide_node.setParentItem(parent_node)

                    guide_nodes.append(guide_node)

        return guide_nodes

    def _selection_changed(self):
        self.model.set_selected_graph_nodes(self.sorted_selected_items)
        self.controller.select_guides_from_graph_nodes()
