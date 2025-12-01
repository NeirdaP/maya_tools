import maya.cmds as cmds
from maya import mel
import pymel.core as pm

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.core.nodes.dag.enums import RigDagType
from smks_core.src.smks_utils.linguistics.naming_conventions import SideName
from smks_core.src.smks_utils.python import check_type


# checking the symmetry of the selected msh using abSymMesh functions
def check_msh_symetry(msh_transform):
    module_file_path = os.path.abspath(abSymMesh.__file__)
    file_path, extention = os.path.splitext(module_file_path)
    maya_safe_path = file_path.replace('\\', '/')
    mel.eval('source "{}.mel";'.format(maya_safe_path))
    # mel.eval('source "C:/system/profiles/erenault/Documents/_scripts/maya_tools/src/concrete/mod/abSymMesh.mel";')
    result = mel.eval('abCheckSym("{}", <<1, 0, 0>>, 0.001, true, true);'.format(msh_transform))
    if result:  # inform the user if the msh is or ain't symmetrical
        raise AttributeError('Given mesh is not symmetrical')
    else:
        pass


def check_wire_name(wire_name):

    for side in 'lrc':
        side_prefix = '{}_'.format(side)
        if wire_name.startswith(side_prefix):
            raise NameError('wire_name should not contain any side prefix.')
    return side_prefix


def get_wire_side(
        wire_type, selected_edges, wire_name, item_type, extra_part="",
        naming_convention=DEFAULT_NAMING_CONVENTION, tolerance=0.0001):

    mcv_tx = pm.xform(selected_edges, ws=True, t=True, q=True)[0]

    if mcv_tx >= tolerance:
        # side = "left"
        side = SideName.LEFT
    elif mcv_tx <= -tolerance:
        # side = "right"
        side = SideName.RIGHT
    else:
        # side = "center"
        side = SideName.CENTER

    extra_part = None if wire_type in ("Lip", ) else extra_part

    # check_type(side, SideName)
    check_type(item_type, RigDagType)
    return naming_convention.get_name(wire_name, item_type, side=side,
                                      extra_part=extra_part)


def generate_curve_from_msh(wire_type, selected_edges, wire_name):  # create a simple curve based on the selected edges
    check_wire_name(wire_name)
    my_wire_name = get_wire_side(wire_type, selected_edges, wire_name,
                                 item_type=RigDagType.NURBS_CURVE)
    curve_from_msh, curve_node = cmds.polyToCurve(form=3, degree=3, conformToSmoothMeshPreview=0,
                                                  n=my_wire_name)
    cmds.delete(my_wire_name, ch=True)
    return curve_from_msh


def curve_rebuild(wire_definition, curve_from_msh):  # rebuild the created curve based on the chosen definition
    # checking if the object is a curve
    if not isinstance(curve_from_msh, str):
        raise TypeError(
            'Expected a wire name of type (str, unicode), got {} (type: {})'.format(
                curve_from_msh, type(curve_from_msh)))
    # checking if given definition is an int
    if not isinstance(wire_definition, int):
        raise TypeError(
            'Expected a wire definition of type int, got {} (type: {})'.format(
                wire_definition, type(wire_definition)))
    cmds.rebuildCurve(curve_from_msh, spans=wire_definition, rebuildType=0, degree=3, keepEndPoints=1)


def create_wire_bs(wire_name, msh_from_edges, result_suffix="_RESULT", bs_suffix="_wire_bs"):
    # creates the blendshapes system
    wire_bs_node = "wire_bs"
    msh_name = '_'.join(msh_from_edges.split('_')[:-1])
    # creates the blendshape
    duplicate_list = cmds.duplicate(msh_from_edges.name(), n='{}_{}{}'.format(msh_name, wire_name, bs_suffix))
    wire_bs = duplicate_list[0]
    # hides the created blendshape
    cmds.setAttr(wire_bs+'.visibility', 0)

    # checks if the _RESULT msh and the blendshape node already exists
    if cmds.objExists('{}'.format(msh_name) + result_suffix) and cmds.objExists(wire_bs_node):
        # questionning the target list
        targets_list = cmds.blendShape(wire_bs_node, query=True, target=True)
        # apply the blendshape to the existing node
        cmds.blendShape(wire_bs_node, edit=True, target=('{}'.format(msh_name) + result_suffix, len(targets_list),
                                                         wire_bs, 1.0))
        # adjusting the targets list
        targets_list = cmds.blendShape(wire_bs_node, query=True, target=True)
        # sets the blendshape weight value
        cmds.setAttr('{}.{}'.format(wire_bs_node, targets_list[-1]), 1.0)
    # the _RESULT msh exists but not the blendshape node
    else:
        if cmds.objExists('{}'.format(msh_name) + result_suffix):
            cmds.blendShape(wire_bs, '{}'.format(msh_name) + result_suffix, n=wire_bs_node, w=[0, 1.0])
            # neither exists
        else:
            cmds.duplicate(msh_from_edges.name(), n='{}'.format(msh_name) + result_suffix)
            cmds.blendShape(wire_bs, '{}'.format(msh_name) + result_suffix, n=wire_bs_node, w=[0, 1.0])
    return wire_bs


def wire_arrangement(full_wire_name, wire_bs):  # cleaning the scene
    wire_grp = "wire_grp"
    rig_grp = "rig_grp"
    # checks if wire_grp and wire_bs already exists and parent them
    if cmds.objExists(wire_grp) and cmds.objExists(wire_bs):
        cmds.parent(full_wire_name, wire_grp)
        cmds.parent(wire_bs, wire_grp)
    # creates wire_grp and parent the wire_bs and the curve
    else:
        cmds.group(n=wire_grp, w=True, em=True)
        cmds.parent(full_wire_name, wire_grp)
        if cmds.objExists(wire_bs):
            cmds.parent(wire_bs, wire_grp)
        else:
            pass

    # checks if rig_grp_already exists
    try:
        cmds.parent(wire_grp, rig_grp)
    except Exception as e:
        print(('Could not parent wire_grp to rig_grp because: {}'.format(e)))


def wire_deformer(full_wire_name, wire_bs):  # creates the wire deformer
    cmds.wire(wire_bs, w=full_wire_name)
