import pymel.core as pm

from smks_core.src.maya.core.decorators import undoable

from maya_tools.src.lib.py_tools.features.auto_wire.builder.create_joints_and_ctrls\
    import create_joints, create_ctrls
from maya_tools.src.lib.py_tools.features.auto_wire.builder.my_functions import (
    generate_curve_from_msh, create_wire_bs, check_msh_symetry, curve_rebuild,
    wire_arrangement, wire_deformer)

from maya_tools.src.lib.py_tools.features.auto_wire.view import MyWidget


class Controller(object):

    def __init__(self):
        super().__init__()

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
            check_msh_symetry(self.msh_transform)
        else:
            pass

    # launches every steps of wire system creation
    @undoable
    def generate_wire_system(self):
        selected_edges = self._selected_edges
        # checks if selected items are edges
        if pm.objExists('root_skin'):
            root_skin = pm.PyNode('root_skin')
        else:
            raise TypeError('Wire needs a root_skin')
            return
        if not isinstance(selected_edges[0], pm.general.MeshEdge):
            raise TypeError('Expecting edges selection')
        # launches generate curve from msh function
        curve_from_msh = generate_curve_from_msh(self._wire_type,
                                                 self._selected_edges,
                                                 self._wire_name)
        # launches curve rebuild function
        curve_rebuild(self._wire_definition, curve_from_msh)

        self.init_msh_transform(selected_edges)
        # launches create wire bs function and gets its result
        wire_bs = create_wire_bs(self._wire_name, self.msh_transform)
        # launches wire arrangement function
        wire_arrangement(curve_from_msh, wire_bs)
        skin_joints = []
        if self.view._create_joints:

            skin_joints = create_joints(curve_from_msh, self._wire_name,
                                        self._wire_type)
        else:
            pass
        if self.view._create_ctrls:
            create_ctrls(curve_from_msh, self._wire_name, self._wire_type,
                         skin_joints)
        else:
            pass

        # launches wire deformer function
        wire_deformer(curve_from_msh, wire_bs)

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
