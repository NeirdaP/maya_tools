from smks_core.logging import LOGGER, Indent

from .graph_items.graph_node_sub_parts import FkAnim, IkAnim, LeaderAnim, \
    FollowerAnim
from .graph_widget import GraphWidget
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum as Ae
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.controller_graph_node import ControllerNode


class PickerGraphWidget(GraphWidget):
    tab_label = 'Picker'

    def __init__(self, asset_name=None, *args, **kwargs):
        super(PickerGraphWidget, self).__init__(asset_name, *args, **kwargs)

    def add_badges(self, node, limb):
        """
        Add badges on every slot of given node.
        :param node:
        :type node: Node
        :param limb:
        :type limb: Limb
        :return: new badges
        :rtype: list
        """
        ind = Indent(0)
        assert self.controller, f'Expected a controller, got: ' \
                                f'{self.controller}.'
        assert self.model, f'Expected a model, got: {self.model}.'
        controller = self.controller
        model = self.model

        settings = limb.sub_parts

        badge_classes = {Ae.FK: FkAnim,
                         Ae.IK: IkAnim,
                         Ae.LEADER: LeaderAnim,
                         Ae.FOLLOWER: FollowerAnim}
        badges = {}
        for sub_type, slots in node.slots.items():
            LOGGER.info(f'{ind.nt(2)}slots: {slots}')
            LOGGER.info(f'{ind.nt(1)}Getting anims from sub_type: {sub_type}...')
            anims = settings.get(sub_type)
            LOGGER.info(f'anims: {anims}')
            if not anims:
                continue
            LOGGER.info(f'{ind.nt(2)}{limb.label} {sub_type} anims '
                        f'({len(anims)}): {anims}')
            i = 0
            for anim, slot in zip(anims, slots):
                label = f'{sub_type}{i + 1}'
                LOGGER.info(f'{ind.nt(3)}label: {label}')
                tooltip = anim.nodeName()
                LOGGER.info(f'{ind.nt(3)}tooltip: {tooltip}')
                # self.draw_controllers(label=label, color=limb.color,
                #                       parent_node=node)
                badge_class = badge_classes.get(sub_type)
                LOGGER.info(f'{ind.nt(3)}badge_class: {badge_class}')
                badge = self.add_badge(badge_class, limb, position=slot,
                                       parent=node, override_label=sub_type)
                badge.set_controller(controller)
                badge.set_model(model)
                badges[sub_type] = badge
                i += 1

    def draw_limb(self, limb_model, limb, edge_color, parent_node=None):
        node = super(PickerGraphWidget, self).draw_limb(limb_model, limb,
                                                        edge_color,
                                                        parent_node=parent_node)
        self.add_badges(node, limb)
        return node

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
