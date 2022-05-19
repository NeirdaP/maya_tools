import unicodedata
import maya.cmds as cmds
import pymel.core as pm
from maya import mel


def check_msh_symetry(msh_transform):
    mel.eval('source "C:/system/profiles/erenault/Documents/_scripts/maya_tools/supa/tools/mod/abSymMesh.mel";')
    result = mel.eval('abCheckSym("{}", <<1, 0, 0>>, 0.001, true, true);'.format(msh_transform))
    print("result: {}".format(result))
    if result:
        raise AttributeError('Given mesh is not symmetrical')
    else:
        pass


def generate_curve_from_msh(wire_name):

    curve_from_msh, curve_node = cmds.polyToCurve(form=3, degree=3, conformToSmoothMeshPreview=0, n=wire_name + "_wire")
    cmds.delete(wire_name + "_wire", ch=True)
    return curve_from_msh


def curve_rebuild(wire_definition, curve_from_msh):
    if not isinstance(curve_from_msh, (str, unicode)):
        raise TypeError(
            'Expected a wire name of type (str, unicode), got {} (type: {})'.format(
                curve_from_msh, type(curve_from_msh)))
    if not isinstance(wire_definition, int):
        raise TypeError(
            'Expected a wire definition of type int, got {} (type: {})'.format(
                wire_definition, type(wire_definition)))
    cmds.rebuildCurve(curve_from_msh, spans=wire_definition, rebuildType=0, degree=3, keepEndPoints=1)


def create_wire_bs(wire_name, msh_from_edges, result_suffix="_RESULT", bs_suffix="_wire_bs"):
    wire_bs_node = "wire_bs"
    msh_name = '_'.join(msh_from_edges.split('_')[:-1])

    duplicate_list = cmds.duplicate(msh_from_edges.name(), n='{}_{}{}'.format(msh_name, wire_name, bs_suffix))
    wire_bs = duplicate_list[0]

    cmds.setAttr(wire_bs+'.visibility', 0)


    if cmds.objExists('{}'.format(msh_name)+ result_suffix) and cmds.objExists(wire_bs_node):
        targets_list = cmds.blendShape(wire_bs_node, query=True, target=True)
        print(targets_list)
        cmds.blendShape(wire_bs_node, edit=True, target=('{}'.format(msh_name)+ result_suffix, len(targets_list),
                                                         wire_bs, 1.0))
        targets_list = cmds.blendShape(wire_bs_node, query=True, target=True)
        cmds.setAttr('{}.{}'.format(wire_bs_node, targets_list[-1]), 1.0 )

    else:
        if cmds.objExists('{}'.format(msh_name) + result_suffix):
            cmds.blendShape(wire_bs, '{}'.format(msh_name) + result_suffix, n=wire_bs_node, w=[0, 1.0])
        else:
            cmds.duplicate(msh_from_edges.name(), n='{}'.format(msh_name) + result_suffix)
            cmds.blendShape(wire_bs, '{}'.format(msh_name) + result_suffix, n=wire_bs_node, w=[0, 1.0])
    return wire_bs

def wire_arrangement(full_wire_name, wire_bs):
    wire_grp = "wire_grp"

    if cmds.objExists(wire_grp) and cmds.objExists(wire_bs):
        cmds.parent(full_wire_name, wire_grp)
        cmds.parent(wire_bs, wire_grp)
    else:
        cmds.group(n=wire_grp, w=True, em=True)
        cmds.parent(full_wire_name, wire_grp)
        if cmds.objExists(wire_bs):
            cmds.parent(wire_bs, wire_grp)
        else:
            pass

    if cmds.objExists("rig_grp"):
        cmds.parent(wire_grp, "rig_grp")
    else:
        pass


def wire_deformer(full_wire_name, wire_bs):
    cmds.wire(wire_bs, w=full_wire_name)


@property
def selected_edges():
    return self.selected_edges()
