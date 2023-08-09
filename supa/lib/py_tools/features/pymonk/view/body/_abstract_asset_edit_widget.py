from abc import abstractmethod

from qtpy import QtWidgets

from smks_core.utils.python.decorators import measure_elapsed_time
from supa.lib.py_tools.features.pymonk.view.body.graph_views.\
    picker_graph_widget import PickerGraphWidget


class _AbstractAssetEditWidget(QtWidgets.QWidget):
    def __init__(self, *args, **kwargs):
        super(_AbstractAssetEditWidget, self).__init__(*args, **kwargs)
        self._controller = None

        self._current_graph_index = 0

        self.setEnabled(False)

        self.setLayout(QtWidgets.QGridLayout())

        self.layout().setContentsMargins(0, 0, 0, 0)

        # Graph Layout --------------------------------------------------------
        self.anim_picker_graph = PickerGraphWidget()

    @property
    def controller(self):
        return self._controller

    @property
    def refresh(self):
        """
        Set to True to force the self.current_graph to re draw itself.
        :return: refresh desired state for the QGraphicsScene.
        :rtype: bool
        """
        return self._refresh

    @property
    def model(self):
        return self.controller.model

    @property
    def current_graph(self):
        return self.graphs[self._current_graph_index]

    # @property
    # def hovered_graph_nodes(self):
    #     """
    #     Return the matching property from self.asset_structure_graph
    #     :return: list of LimbLoc instances associated with hovered graph nodes
    #     :rtype: list
    #     """
    #     return self.current_graph.hovered_graph_nodes

    # @property
    # def selected_graph_nodes(self):
    #     return self.current_graph.selected_graph_nodes

    @abstractmethod
    def set_controller(self, controller):
        pass

    def set_mode(self, index):
        self.controller.set_mode(index)

    def tab_changed(self, index):
        self._current_graph_index = index
        if self.refresh:
            self.controller.update_current_asset_display()
            # self.set_mode(index)  # TO FIX

    def initialize(self):
        self.setEnabled(True)
        for graph in self.graphs:
            graph.initialize()

    def set_current_limbs(self, selected_limbs, limbs_dict):
        self.limb_editor.set_current_limbs(selected_limbs, limbs_dict)
        self.selected_limbs_label.set_selected_limbs(selected_limbs)
