from .graph_widget import GraphWidget, Indent


class LimbsGraphWidget(GraphWidget):

    def __init__(self, asset_name=None, *args, **kwargs):
        super(LimbsGraphWidget, self).__init__(asset_name, *args, **kwargs)

    def draw_limb(self, limb_model, limb, edge_color, parent_node=None):
        node = super(LimbsGraphWidget, self).draw_limb(limb_model, limb,
                                                       edge_color,
                                                       parent_node=parent_node)
        badges = self.add_badges(node)
        # for badge in badges:
        #     self.model.register_node(badge, limb_model)

        # guides = limb_model.get_guides()
        # for guide in guides:
        #     self.draw_guides(label=guide.nodeName(), color=limb.color,
        #                      parent_node=node)

