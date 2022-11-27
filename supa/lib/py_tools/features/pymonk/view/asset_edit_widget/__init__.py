from qtpy import QtWidgets, QtGui, QtCore
# from .char_editor import CharEditor
from .graph_widget import GraphWidget
from .selected_limbs_label import SelectedLimbsLabel
from .limb_editor import LimbEditor
from supa import resources
# from supa.lib.py_tools.qt import smart_widgets as sw


class AssetEditWidget(QtWidgets.QWidget):
    def __init__(self, *args, **kwargs):
        super(AssetEditWidget, self).__init__(*args, **kwargs)
        self._controller = None

        self.setEnabled(False)

        self.setLayout(QtWidgets.QGridLayout())

        self.layout().setContentsMargins(0, 0, 0, 0)
        # for col, stretch in enumerate([10, 10, 50]):
        #     self.layout().setColumnStretch(col, stretch)

        # self.char_editor = CharEditor(self.controller)

        # Graph Layout --------------------------------------------------------
        graph_layout = QtWidgets.QVBoxLayout()
        graph_layout.setContentsMargins(0, 0, 0, 0)
        self.graph = GraphWidget()
        # self.selected_limbs_label = SelectedLimbsLabel()
        graph_layout.addWidget(self.graph)
        # graph_layout.addWidget(self.selected_limbs_label)
        # ----------------------------------------------------------------------

        # self.limb_editor = LimbEditor()

        # self.layout().addWidget(self.char_editor, 0, 0)
        # for column in (40, 20, 40):
        #     self.layout().setColumnStretch(column, 40)

        # icon
        # logo_layout = QtWidgets.QVBoxLayout()
        # logo_label = QtWidgets.QLabel()
        # pixmap = QtGui.QPixmap(resources.get_icon_path_from_name(
        #     'pymonk_yellow'))
        #
        # # # Try to get a transparent icon
        # # mask = pixmap.createMaskFromColor(QtGui.QColor(10, 10, 10, 10),
        # #                                   QtCore.Qt.MaskInColor)
        # # # pixmap.fill(QtGui.QColor(150, 150, 150, 126))
        # # pixmap.setMask(mask)
        #
        # logo_layout.addStretch()
        # logo_label.setPixmap(pixmap)
        # logo_layout.addWidget(logo_label)

        # self.layout().addLayout(logo_layout, 0, 0)
        self.layout().addLayout(graph_layout, 0, 1)
        # self.layout().addWidget(self.limb_editor, 0, 2)

    @property
    def controller(self):
        return self._controller

    @property
    def hovered_graph_nodes(self):
        """
        Return the matching property from self.graph
        :return: list of LimbLoc instances associated with hovered graph nodes
        :rtype: list
        """
        return self.graph.hovered_graph_nodes

    @property
    def selected_graph_nodes(self):
        return self.graph.selected_graph_nodes

    def set_node_position(self, *args, **kwargs):
        self.graph.set_node_position(*args, **kwargs)

    def set_controller(self, controller):
        self._controller = controller

        self.graph.set_controller(self.controller)
        # self.selected_limbs_label.set_controller(self.controller)
        # self.limb_editor.set_controller(self.controller)

    def draw_limb(self, *args, **kwargs):
        return self.graph.draw_limb(*args, **kwargs)

    def update(self):
        self.setEnabled(True)
        self.graph.update()
        # self.limb_editor.update()

    # def init_selected_limb_buttons(self):
    #     self.limb_editor.init_selected_limb_buttons()

    def set_current_limbs(self, selected_limbs, limbs_dict):
        self.limb_editor.set_current_limbs(selected_limbs, limbs_dict)
        self.selected_limbs_label.set_selected_limbs(selected_limbs)
