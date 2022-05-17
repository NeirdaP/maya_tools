import unicodedata

import maya.cmds as cmds
import pymel.core as pm


def generate_curve_from_msh(wire_name):

    cmds.polyToCurve(form=3, degree=3, conformToSmoothMeshPreview=0, n=wire_name + "_wire")
    cmds.delete(wire_name + "_wire", ch=True)


def curve_rebuild(wire_definition, wire_name):
    if not isinstance(wire_name, (str, unicode)):
        raise TypeError(
            'Expected a wire name of type (str, unicode), got {} (type: {})'.format(
                wire_name, type(wire_name)))
    if not isinstance(wire_definition, int):
        raise TypeError(
            'Expected a wire definition of type int, got {} (type: {})'.format(
                wire_definition, type(wire_definition)))
    cmds.rebuildCurve(wire_name + "_wire", spans=wire_definition, rebuildType=0, degree=3, keepEndPoints=1)


def create_wire_bs(wire_name, msh_from_edges):
    wire_grp = "wire_grp"
    full_wire_name = wire_name + "_wire"
    wire_bs_node = "wire_bs"

    cmds.duplicate(msh_from_edges.name(), n='{}'.format(msh_from_edges) + '_{}'.format(wire_name) + "_wire_bs")
    wire_bs = '{}'.format(msh_from_edges) + '_{}'.format(wire_name) + "_wire_bs"
    cmds.blendShape(wire_bs, msh_from_edges.name(), n=wire_bs_node, w=[0, 1.0])

    if cmds.objExists(wire_grp):
        cmds.parent(wire_bs, wire_grp)
        cmds.parent(full_wire_name, wire_grp)
    else:
        cmds.group(n=wire_grp, w=True, em=True)
        cmds.parent(wire_bs, wire_grp)
        cmds.parent(full_wire_name, wire_grp)
    if cmds.objExists("rig_grp"):
        cmds.parent(wire_grp, "rig_grp")
    else:
        pass


def wire_deformer(wire_name, msh_from_edges):
    full_wire_name = '{}'.format(wire_name) + "_wire"
    wire_bs = '{}'.format(msh_from_edges) + '_{}'.format(wire_name) + "_wire_bs"
    cmds.wire(wire_bs, w=full_wire_name)


@property
def selected_edges():
    return self.selected_edges()
