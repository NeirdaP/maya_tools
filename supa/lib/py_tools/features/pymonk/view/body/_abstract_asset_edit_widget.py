from abc import abstractmethod

from qtpy.QtWidgets import QWidget, QGridLayout

from supa.lib.py_tools.features.pymonk.view.body.graph_views.\
    picker_graph_widget import PickerGraphWidget


class _AbstractAssetEditWidget(QWidget):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None

        self._current_graph_index = 0

        self.setEnabled(False)

        self.setLayout(QGridLayout())

        self.layout().setContentsMargins(0, 0, 0, 0)

        # Graph Layout --------------------------------------------------------
        self.anim_picker_graph = PickerGraphWidget()

    @property
    def controller(self):
        return self._controller

    @property
    def refresh(self) -> bool:
        """
        Set to True to force the self.current_graph to re draw itself.
        Returns:
            refresh desired state for the QGraphicsScene.
        """
        return self._refresh

    @property
    def model(self):
        return self.controller.model

    @property
    def current_graph(self):
        return self.graphs[self._current_graph_index]

    @abstractmethod
    def set_controller(self, controller):
        self._controller = controller
        for graph in self.graphs:
            graph.set_controller(self.controller)
            graph.connect_context_menu_signal()

    def set_mode(self, index: int):
        self.controller.set_mode(index)

    def tab_changed(self, index: int):
        self._current_graph_index = index
        # for graph in self.graphs:
        #     if graph is self.current_graph:
        #         graph.connect_context_menu_signal()
        #     else:
        #         graph.disconnect_context_menu_signal()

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
