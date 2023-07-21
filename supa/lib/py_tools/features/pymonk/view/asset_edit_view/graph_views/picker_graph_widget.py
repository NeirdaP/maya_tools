from .graph_widget import GraphWidget
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.controller_graph_node import ControllerNode


class PickerGraphWidget(GraphWidget):

    def __init__(self, asset_name=None, *args, **kwargs):
        super(PickerGraphWidget, self).__init__(asset_name, *args, **kwargs)

    def draw_limb(self, limb_model, limb, edge_color, parent_node=None):
        node = super(PickerGraphWidget, self).draw_limb(limb_model, limb,
                                                        edge_color,
                                                        parent_node=parent_node)
        settings = (('fk', limb.fk_anims),
                    ('ik', limb.ik_anims),
                    ('leaders', limb.leader_anims),
                    ('follower', limb.follower_anims))
        for sub_type, anims in settings:
            for i, anim in enumerate(anims):
                label = f'{sub_type}{i + 1}'
                tooltip = anim.nodeName()
                self.draw_controllers(label=label, color=limb.color,
                                      parent_node=node)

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

    def draw_controllers(self, label, color, parent_node=None):
        if not label:
            raise ValueError('Expected a label, got {}'.format(label))
        if not color:
            raise ValueError('Expected a color, got {}'.format(color))
        # Create node
        node = ControllerNode(self, label=label)
        node.set_controller(self.controller)
        node.set_model(self.model)
        self.scene().addItem(node)

        node.set_node_color(color)
        if parent_node:
            node.setParentItem(parent_node)
        return node
