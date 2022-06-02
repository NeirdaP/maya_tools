import maya.cmds as cmds
import pymel.core as pm
from smks_core.utils.maya import decorators
from supa.lib.py_tools.features.auto_wire.builder import my_functions
from supa.lib.py_tools.features.auto_wire.view import MyWidget
from supa.lib.py_tools.features.auto_wire.builder import create_joints_and_ctrls


class Controller(object):

    def __init__(self):
        super(Controller, self).__init__()

    # gets the msh from given edges selection
    def init_msh_transform(self, pm_edge_selection):
        single_edge = pm_edge_selection[0]
        shape = single_edge.node()
        self.msh_transform = shape.getParent()

    # launches the symmetry checking function
    def check_symetry(self):
        selected_edges = self._selected_edges
        if self.view._check_symmetry:
            self.init_msh_transform(selected_edges)
            my_functions.check_msh_symetry(self.msh_transform)
        else:
            pass

    # launches every steps of wire system creation
    @decorators.undoable
    def generate_wire_system(self):
        selected_edges = self._selected_edges
        # checks if selected items are edges
        if not isinstance(selected_edges[0], pm.general.MeshEdge):
            raise TypeError('Expecting edges selection')
        # launches generate curve from msh function
        curve_from_msh = my_functions.generate_curve_from_msh(self._wire_type, self._selected_edges, self._wire_name)
        # launches curve rebuild function
        my_functions.curve_rebuild(self._wire_definition, curve_from_msh)

        self.init_msh_transform(selected_edges)
        # launches create wire bs function and gets its result
        wire_bs = my_functions.create_wire_bs(self._wire_name, self.msh_transform)
        # launches wire arrangement function
        my_functions.wire_arrangement(curve_from_msh, wire_bs)
        skin_joints = []
        if self.view._create_joints:

            skin_joints = create_joints_and_ctrls.create_joints(curve_from_msh, self._wire_name, self._wire_type)
        else:
            pass
        if self.view._create_ctrls:
            create_joints_and_ctrls.create_ctrls(curve_from_msh, self._wire_name, self._wire_type, skin_joints)
        else:
            pass

        # launches wire deformer function
        my_functions.wire_deformer(curve_from_msh, wire_bs)

    # launches wire system creation functions except the blendshapes
    def create_simple_wire(self):
        selected_edges = self._selected_edges
        if not isinstance(selected_edges[0], pm.general.MeshEdge):
            raise TypeError('Expecting edges selection')
        curve_from_msh = my_functions.generate_curve_from_msh(self._wire_type, self._selected_edges, self._wire_name)
        my_functions.curve_rebuild(self._wire_definition, curve_from_msh)
        self.init_msh_transform(selected_edges)
        # launches create wire bs function and gets its result
        wire_bs = my_functions.create_wire_bs(self._wire_name, self.msh_transform)
        self.init_msh_transform(selected_edges)
        my_functions.wire_arrangement(curve_from_msh, wire_bs)

        if self.view._create_joints:
            create_joints_and_ctrls.create_joints(curve_from_msh, self._wire_name, self._wire_type, skin_joints=[])
        else:
            pass
        if self.view._create_ctrls:
            create_joints_and_ctrls.create_crtls(curve_from_msh, self._wire_name, self._wire_type)
        else:
            pass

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

    @property
    def _wire_type(self):
        return self.view._wire_type
