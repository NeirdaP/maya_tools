from typing import Tuple, List, Type

from PySide2.QtWidgets import QGraphicsView

from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.logging import LOGGER, get_
from smks_core.src.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.python.dicts import print_dict

# from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_widget import GraphWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.guide_graph_nodes import \
    (BaseGuideGraphNode, TipGuideGraphNode, UpGuideGraphNode, SplitGuideGraphNode, )


# class GuidesGraphWidget(GraphWidget):
class GuidesGraphWidget(QGraphicsView):
    # tab_label = 'Guides'

    # def draw_limb(self, limb: MayaLimb, parent_node=None):
    #     node = super().draw_limb(limb, parent_node)
    #     # self.draw_guides(limb, parent_node=node)

    @staticmethod
    def _get_graph_nodes_from_guides(
            limb: MayaLimb) -> List[Tuple[str, Type[BaseGuideGraphNode]]]:
        base_guide = limb.base_guide
        split_guides_list = limb.split_guides
        tip_guide = limb.tip_guide
        up_guide = limb.up_guide

        guide_joints_list = limb.guide_joints
        graph_nodes = [(base_guide, BaseGuideGraphNode), ]
        for guide in split_guides_list:
            graph_nodes.append((guide, SplitGuideGraphNode))
        if tip_guide:
            graph_nodes.append((tip_guide, TipGuideGraphNode))
        if up_guide:
            graph_nodes.append((up_guide, UpGuideGraphNode))

        print_list(graph_nodes, 'settings')
        return graph_nodes

    def draw_guides(self, limb: MayaLimb, parent_node=None) -> list:
        if not limb:
            raise ValueError(f'Expected a limb, got {limb}')
        # if not color:
        #     raise ValueError('Expected a color, got {}'.format(color))
        # Create node

        LOGGER.info(f'limb: {limb}')

        assert self.controller, (f'Expected a controller, got: '
                                 f'{self.controller}.')
        assert self.model, f'Expected a model, got: {self.model}.'
        controller = self.controller
        model = self.model

        guide_nodes_list = []

        if not limb.guides:
            return []


        slots = parent_node.guide_slots
        print_dict(slots, 'slots')

        for sub_type, slots in slots.items():
            LOGGER.info(f'sub_type: {sub_type}')
            LOGGER.info(f'slots: {slots}')
            if sub_type == 'guides':

                graph_nodes = self._get_graph_nodes_from_guides(limb)

                for i, (guide, guide_graph_node_class) in enumerate(graph_nodes):
                    LOGGER.info(f'{get_(1)}i: {i}')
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
