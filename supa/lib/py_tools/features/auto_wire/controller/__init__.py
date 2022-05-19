import maya.cmds as cmds
import pymel.core as pm
from maya import mel
from supa.lib.py_tools.features.auto_wire.builder import my_functions
from supa.lib.py_tools.features.auto_wire.view import MyWidget


class Controller(object):

    def __init__(self):
        super(Controller, self).__init__()

    def init_msh_transform(self, pm_edge_selection):
        single_edge = pm_edge_selection[0]
        shape = single_edge.node()
        self.msh_transform = shape.getParent()

    def check_symetry(self):
        selected_edges = self._selected_edges
        self.init_msh_transform(selected_edges)
        my_functions.check_msh_symetry(self.msh_transform)

    def generate_wire_system(self):
        selected_edges = self._selected_edges
        if not isinstance(selected_edges[0], pm.general.MeshEdge):
            raise TypeError('Expecting edges selection')

        curve_from_msh = my_functions.generate_curve_from_msh(self._wire_name)

        my_functions.curve_rebuild(self._wire_definition, curve_from_msh)

        self.init_msh_transform(selected_edges)

        wire_bs = my_functions.create_wire_bs(self._wire_name, self.msh_transform)

        my_functions.wire_arrangement(curve_from_msh, wire_bs)

        my_functions.wire_deformer(curve_from_msh, wire_bs)


    def create_simple_wire(self):
        selected_edges = self._selected_edges
        if not isinstance(selected_edges[0], pm.general.MeshEdge):
            raise TypeError('Expecting edges selection')

        my_functions.generate_curve_from_msh(self._wire_name)
        my_functions.curve_rebuild(self._wire_definition, self._wire_name)
        self.init_msh_transform(selected_edges)
        my_functions.wire_arrangement(self._wire_name, self.msh_transform)

    def show_view(self):
        self.view = MyWidget(self)
        self.view.show()

    @property
    def _selected_edges(self):
        return pm.ls(sl=True)

    @property
    def _wire_name(self):
        return self.view.wire_name

    @property
    def _wire_definition(self):
        return self.view.wire_definition
