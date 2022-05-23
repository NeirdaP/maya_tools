from qtpy import QtWidgets
from .char_editor import CharEditor
from .graph_widget import GraphWidget
from .selected_limbs_label import SelectedLimbsLabel
from .limb_editor import LimbEditor


class CharEditWidget(QtWidgets.QWidget):
    def __init__(self, controller, *args, **kwargs):
        super(CharEditWidget, self).__init__(*args, **kwargs)
        self.controller = controller

        self.setEnabled(False)

        self.setLayout(QtWidgets.QGridLayout())

        self.layout().setContentsMargins(0, 0, 0, 0)
        for col, stretch in enumerate([10, 10, 50]):
            self.layout().setColumnStretch(col, stretch)

        self.char_editor = CharEditor(self.controller)

        # Graph Layout --------------------------------------------------------
        graph_layout = QtWidgets.QVBoxLayout()
        graph_layout.setContentsMargins(0, 0, 0, 0)
        self.graph = GraphWidget(self.controller)
        self.selected_limbs_label = SelectedLimbsLabel(self.controller)
        graph_layout.addWidget(self.graph)
        graph_layout.addWidget(self.selected_limbs_label)
        # ----------------------------------------------------------------------

        self.limb_editor = LimbEditor(self.controller)

        self.layout().addWidget(self.char_editor, 0, 0)
        self.layout().addLayout(graph_layout, 0, 1)
        self.layout().addWidget(self.limb_editor, 0, 2)

    def init_selected_limb_buttons(self):
        self.limb_editor.init_selected_limb_buttons()

    def set_current_limbs(self, selected_limbs, limbs_dict):
        self.limb_editor.set_current_limbs(selected_limbs, limbs_dict)
        self.selected_limbs_label.set_selected_limbs(selected_limbs)

    def draw_char(self, graph_dict):
        self.graph.draw_char(graph_dict)
        self.setEnabled(True if graph_dict else False)
