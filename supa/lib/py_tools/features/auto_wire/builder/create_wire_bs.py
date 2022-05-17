import maya.cmds as cmds
from supa.lib.py_tools.features.auto_wire.controller.curve_from_edges import generate_curve_from_msh


def create_wire_bs(wire_name, _msh_from_edges):
    print(_msh_from_edges)
    #cmds.duplicate(_msh_from_edges, n='MonMsh {}'.format(wire_name) + "_bs")
