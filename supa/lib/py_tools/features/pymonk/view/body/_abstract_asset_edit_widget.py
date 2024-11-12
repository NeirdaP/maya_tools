from abc import abstractmethod

from qtpy.QtWidgets import QWidget, QGridLayout

from supa.lib.py_tools.features.pymonk.view.body.tabs.picker.anim_picker_tab_widget import \
    AnimPickerTabWidget


class _AbstractAssetEditWidget(QWidget):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None

        self._current_tab_index = 0

        self.setEnabled(False)

        self.setLayout(QGridLayout())

        self.layout().setContentsMargins(0, 0, 0, 0)

        # Graph Layout --------------------------------------------------------
        # self.anim_picker_graph = PickerGraphWidget()
        self.picker_tab = AnimPickerTabWidget()

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    @property
    def refresh(self) -> bool:
        """
        Set to True to force the self.current_graph to re draw itself.
        Returns:
            refresh desired state for the QGraphicsScene.
        """
        return self._refresh

    @property
    def current_graph(self):
        return self.tabs[self._current_tab_index].graph

    @abstractmethod
    def set_controller(self, controller):
        self._controller = controller
        for tab in self.tabs:
            tab.set_controller(controller)


    def set_mode(self, index: int):
        self.controller.set_mode(index)

    def tab_changed(self, index: int):
        self._current_tab_index = index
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
        for tab in self.tabs:
            tab.graph.initialize()

    def set_current_limbs(self, selected_limbs, limbs_dict):
        self.limb_editor.set_current_limbs(selected_limbs, limbs_dict)
        self.selected_limbs_label.set_selected_limbs(selected_limbs)
