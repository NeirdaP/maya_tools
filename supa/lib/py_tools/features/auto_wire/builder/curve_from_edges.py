import maya.cmds as cmds
from supa.lib.py_tools.features.auto_wire.controller.__init__ import _selected_edges


def generate_curve_from_msh(wire_name, selected_edges):
    print(selected_edges)

    for edges in selected_edges:
        cmds.polyToCurve(form=3, degree=3, conformToSmoothMeshPreview=0, n=wire_name + "_wire")
        cmds.delete(wire_name + "_wire", ch=True)

@property
def selected_edges():
    return self.selected_edges()


@property
def _msh_from_curve(self):
    msh = selected_edges[0].split('.')[0]
    return self.msh
