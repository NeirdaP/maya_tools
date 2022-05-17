import maya.cmds as cmds
import pymel.core as pm
from supa.lib.py_tools.features.auto_wire.builder import my_functions
from supa.lib.py_tools.features.auto_wire.view import MyWidget


class Controller(object):
    pm_edge_selection = pm.ls(sl=True)
    single_edge = pm_edge_selection[0]
    shape = single_edge.node()
    msh_transform = shape.getParent()
    msh_name = msh_transform.nodeName()

    def __init__(self):
        super(Controller, self).__init__()

    def generate_wire_system(self):
        selected_edges = self._selected_edges

        my_functions.generate_curve_from_msh(self._wire_name, selected_edges)
        my_functions.curve_rebuild(self._wire_definition, self._wire_name)
        my_functions.create_wire_bs(self._wire_name, self.msh_name )



    def generate_curve_from_msh(self):
        curve_from_edges.generate_curve_from_msh(self._wire_name, self._selected_edges)

    def curve_rebuilder(self):
        curve_rebuild.curve_rebuild(self._wire_definition, self._wire_name)

    def create_wire_bs(self):
        pass
        #create_wire_bs.create_wire_bs(self._wire_name, self._msh_from_edges)

    def show_view(self):
        self.view = MyWidget(self)
        self.view.show()


    @property
    def _selected_edges(self):
        return cmds.ls(sl=True)

    @property
    def _wire_name(self):
        return self.view.wire_name

    @property
    def _wire_definition(self):
        return self.view.wire_definition

    @property
    def _msh_from_edges(self):
        return self.msh_from_selected_edges()
