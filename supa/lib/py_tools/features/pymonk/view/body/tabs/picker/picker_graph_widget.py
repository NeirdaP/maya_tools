from typing import Dict

from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.src.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    badge_graph_nodes import BadgeGraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    graph_node import GraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    limb_graph_nodes import PycoeurLimbNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.\
    square_selection_graph_widget import SquareSelectionGraphWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    anim_graph_nodes import (FkAnim, IkAnim, BendAnim, MicroAnim,
                                                                                                       BendExtremeAnim, )

class PickerGraphWidget(SquareSelectionGraphWidget):
    def __init__(self, asset_name=None, parent=None):
        super().__init__(asset_name, parent=parent)
        self.setMinimumSize(400, 400)

    def create_limb_node(self, limb, parent=None) -> PycoeurLimbNode:
        return PycoeurLimbNode(self, limb, parent=parent)

    def add_badges(self, node: GraphNode,
                   limb: MayaLimb) -> Dict[str, BadgeGraphNode]:
        """
        Add badges on every slot of given node.
        Args:
            node:
            limb:

        Returns:
            new badges
        """
        assert self.controller, (f'Expected a controller, got: '
                                f'{self.controller}.')
        assert self.model, f'Expected a model, got: {self.model}.'
        controller = self.controller
        model = self.model

        settings = limb.sub_parts

        badge_classes = {LimbAttribute.FK: FkAnim,
                         LimbAttribute.IK: IkAnim,
                         LimbAttribute.BEND_EXTREME: BendExtremeAnim,
                         LimbAttribute.BEND: BendAnim,
                         LimbAttribute.MICRO: MicroAnim}
        badges = {}
        for sub_type, slots in node.slots.items():
            anims = settings.get(sub_type)
            if not anims:
                continue
            i = 0
            step = len(slots) // len(anims)

            sub_name = sub_type.upper()
            if sub_type in ('leader', ):
                sub_name = 'SUB'
            elif sub_type in ('follower', ):
                sub_name = 'SUB'

            for anim in anims:
                label = f'{sub_name}{i + 1}'
                slot = slots[step * i]
                # label = str(i + 1)
                badge_class = badge_classes.get(sub_type)

                badge = self.add_badge(badge_class, limb, position=slot,
                                       parent=node, override_label=label)
                badge.set_controller(controller)
                badge.set_model(model)
                badge.setToolTip(anim.nodeName())

                color_name = self.controller.get_item_color(anim)
                # LOGGER.info(f'color {color_name} detected from anim {anim}')

                q_color = self.get_q_color(color_name)
                badge.set_node_color(q_color)

                model.register_node(badge, anim)
                badges[sub_type] = badge
                i += 1
        return badges

    def draw_limb(self, limb, parent_node=None):
        node = super().draw_limb(limb, parent_node)
        self.add_badges(node, limb)
        return node

    def _selection_changed(self):
        self.model.set_selected_graph_nodes(self.sorted_selected_items)
        self.controller.select_anims_from_graph_nodes()

    # def draw_controllers(self, label, color, parent_node=None):
    #     if not label:
    #         raise ValueError(f'Expected a label, got {label}')
    #     if not color:
    #         raise ValueError(f'Expected a color, got {color}')
    #     # Create node
    #     node = ControllerNode(self, label=label)
    #     node.set_controller(self.controller)
    #     node.set_model(self.models)
    #     self.scene().addItem(node)
    #
    #     node.set_node_color(color)
    #     if parent_node:
    #         node.setParentItem(parent_node)
    #     return node
