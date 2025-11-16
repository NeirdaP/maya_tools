import pymel.core as pm

# Core - Maths
from smks_core.src.smks_utils.maths import Vector3

# Core - Maya
from smks_core.src.maya.nodes.attributes.connections import connect_items
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.nodes.dag.hierarchy import add_null
from smks_core.src.maya.rigging.utils import add_cancel_null

# Core - Pymel
from smks_core.src.pymel.core.utils import create_controller
from smks_core.src.pymel.core.nodes.dag.dag_node_utils import create_joint


def get_sorted_mcv_list(mcv, wire_type):
    mcv_tx_list = []
    mcv_tx_dict = {}
    if wire_type != 'Lip':

        for cv in mcv:
            tx = abs(pm.xform(cv, ws=True, t=True, q=True)[0])
            mcv_tx_list.append(tx)
            mcv_tx_dict[tx] = cv
    else:
        for cv in mcv:
            tx = pm.xform(cv, ws=True, t=True, q=True)[0]
            mcv_tx_list.append(tx)
            mcv_tx_dict[tx] = cv

    sorted_mcv_tx_list = sorted(mcv_tx_list)
    sorted_mcvs = [mcv_tx_dict.get(tx) for tx in sorted_mcv_tx_list]

    sorted_mcv_len = len(sorted_mcvs)
    if len(mcv) != len(sorted_mcvs):
        raise IndexError('Unexpected lengths for sorted_mcv{} and mcv{}'.format(len(sorted_mcvs), len(mcv)))

    return sorted_mcvs

def get_name_from_pos(sorted_mcvs, wire_type):
    """
    Retrn a list of name parts depending on the amount of CVs on the given
    curve_from_msh NurbsCurve shape
    :param sorted_mcvs: sorted_middle_cvs
    :type sorted_mcvs: list
    :return: list of name parts
    :rtype: list
    """
    sorted_mcv_len = len(sorted_mcvs)
    names = None

    if wire_type != 'Lip':

        if sorted_mcv_len == 1:
            names = ['Mid']

        elif sorted_mcv_len == 3:
            names = ['In', 'Mid', 'Out']

        elif sorted_mcv_len == 5:
            names = ['In_A', 'In_B', 'Mid', 'Out_B', 'Out_A']

        elif sorted_mcv_len == 7:
            names = ['In_A', 'In_B', 'Mid_A', 'Mid_B', 'Mid_C', 'Out_B', 'Out_A']

        elif sorted_mcv_len == 9:

            names = ['In', 'In_A', 'In_B', 'Mid_A', 'Mid_B', 'Mid_C', 'Out_B', 'Out_A', 'Out']
        else:
            raise IndexError('Expected a 2, 4, 6, 8 or 10 CVs long curve, '
                             'got {}'.format(len(sorted_mcv_len)))
    else:
        if sorted_mcv_len == 1:
            names = ['']
        elif sorted_mcv_len == 3:
            names = ['', '', '']
        elif sorted_mcv_len == 5:
            names = ['Out', '', '', '', 'Out']
        elif sorted_mcv_len ==7:
            names = ['Out', '', 'Mid', '', 'Mid', '', 'Out']
        elif sorted_mcv_len ==9:
            names = ['Out', 'Out_B', 'Mid_B', 'Mid', '', 'Mid', 'Mid_B', 'Out_B', 'Out']
        else:
            raise IndexError('Expected a 2, 4, 6, 8 or 10 CVs long curve, '
                             'got {}'.format(len(sorted_mcv_len)))


    if len(names) != len(sorted_mcvs):
        raise IndexError('Unexpected lengths for name{} and mcv{}'.format(len(names), len(sorted_mcvs)))
    return names

def get_side_from_cvs_pos(cvs, tolerance=0.0001):
    print(cvs)

    sides = []
    for cv in cvs:
        mcv_tx = pm.xform(cv, ws=True, t=True, q=True)[0]

        if mcv_tx >= tolerance:
            side = "left"
        elif mcv_tx <= -tolerance:
            side = "right"
        else:
            side = "center"
        sides.append(side)

    return sides



def get_color_from_pos(mcv, tolerance=0.0001):
    mcv_tx = pm.xform(mcv, ws=True, t=True, q=True)[0]
    if mcv_tx >= tolerance:
        color = 6
    elif mcv_tx <= -tolerance:
        color = 13
    else:
        color = 17
    return color


def check_wire_name(wire_name):

    for side in 'lrc':
        side_prefix = '{}_'.format(side)
        if wire_name.startswith(side_prefix):
            raise NameError('wire_name should not contain any side prefix.')


def get_middle_cvs(curve_from_msh, wire_name):
    check_wire_name(wire_name)

    # recuperation des CVs intermediaires (tout sauf extremites)
    curve_cvs = pm.ls(curve_from_msh + ".cv[*]", fl=True)
    middle_cvs = curve_cvs[2:-2]
    return middle_cvs

def get_extreme_cvs(curve_from_msh, wire_name):
    check_wire_name(wire_name)
    curve_cvs = pm.ls(curve_from_msh + ".cv[*]", fl=True)
    print(curve_cvs)
    extreme_cvs = [curve_cvs[0], curve_cvs[-1]]
    return extreme_cvs

def create_joints(curve_from_msh, wire_name, wire_type):
    middle_cvs = get_middle_cvs(curve_from_msh, wire_name)
    extreme_cvs = get_extreme_cvs(curve_from_msh, wire_name)
    sorted_middle_cvs = get_sorted_mcv_list(middle_cvs, wire_type)
    name_list = get_name_from_pos(sorted_middle_cvs, wire_type)
    extreme_name_list =['corner', 'corner']
    sides = get_side_from_cvs_pos(sorted_middle_cvs)
    extreme_side = get_side_from_cvs_pos(extreme_cvs)
    if pm.objExists('root_skin'):
        root_skin = pm.PyNode('root_skin')
    else:
        raise TypeError('Wire needs a root_skin')
        return

    if len(sorted_middle_cvs) != len(name_list):
        raise IndexError('Unexpected lenghts for middle_cvs{} and name_list{}'.format(len(sorted_middle_cvs),
                                                                                      len(name_list)))

    # Creation des skin_joints et des parent nulls
    skin_joints = []
    corner_skin_joints =[]
    if wire_type == 'Lip':
        for i, ecv in enumerate(extreme_cvs):
            corner_name = list(extreme_side[i])[0] + '_' + wire_type.lower() + '_corner_skin'
            if pm.objExists(corner_name):
                corner_skin_joints.append(corner_name)
            else:

                ecv_pos = pm.xform(ecv, query=True, t=True, ws=True)
                pm.select(cl=True)
                my_joint = create_joint(wire_type.lower(), extra_part=extreme_name_list[i], side=extreme_side[i])
                pm.xform(my_joint, t=ecv_pos, ws=True)
                skin_joints.append(my_joint)
                corner_skin_joints.append(corner_name)
                # skin_joints.append(corner_skin_joints)
                pm.parent(my_joint, root_skin)

    for i, mcv in enumerate(sorted_middle_cvs):
        mcv_pos = pm.xform(mcv, query=True, t=True, ws=True)
        pm.select(cl=True)
        my_joint = create_joint(wire_name, extra_part=name_list[i], side=sides[i])
        pm.xform(my_joint, t=mcv_pos, ws=True)

        skin_joints.append(my_joint)
        pm.parent(my_joint, root_skin)

    skin_joints.append(root_skin)

    # Creation du skinCluster
    skin_joints.extend(corner_skin_joints)
    pm.select(skin_joints)
    pm.skinCluster(skin_joints, curve_from_msh, tsb=True)


    return skin_joints

def create_ctrls(curve_from_msh, wire_name, wire_type, skin_joints):

    middle_cvs = get_middle_cvs(curve_from_msh, wire_name)
    extreme_cvs = get_extreme_cvs(curve_from_msh, wire_name)
    sorted_middle_cvs = get_sorted_mcv_list(middle_cvs, wire_type)
    name_list = get_name_from_pos(sorted_middle_cvs, wire_type)
    extreme_name_list = ['corner', 'corner']
    sides = get_side_from_cvs_pos(sorted_middle_cvs)
    extreme_side = get_side_from_cvs_pos(extreme_cvs)
    ctrls = []
    corner_ctrls = []
    parent_nulls =[]

    if wire_type == 'Lip':
        for i, e in enumerate(extreme_cvs):
            corner_name = list(extreme_side[i])[0]+'_'+wire_type.lower()+'_corner_anim'
            if pm.objExists(corner_name):
                corner_ctrls.append(corner_name)
            else:
                ecv_pos = pm.xform(e, query=True, t=True, ws=True)
                pm.select(cl=True)
                my_ctrl = create_controller(core_name=wire_type.lower(),
                                            shape_preset=ShapePreset.SQUARE,
                                            extra_part=extreme_name_list[i],
                                            side=extreme_side[i],
                                            scale=Vector3(0.1, 0.1, 0.1),
                                            shape_direction=(0, 0, 1))
                my_ctrl.getShape().overrideEnabled.set(1)
                my_ctrl.getShape().overrideColor.set(get_color_from_pos(e))

                parent_null = add_null(my_ctrl)
                pm.xform(parent_null, t=ecv_pos, ws=True)
                ctrls.append(my_ctrl)
                parent_nulls.append(parent_null)

    for i, mcv in enumerate(sorted_middle_cvs):
        mcv_pos = pm.xform(mcv, query=True, t=True, ws=True)
        pm.select(cl=True)
        my_ctrl = create_controller(core_name=wire_name,
                                    shape_preset=ShapePreset.SQUARE,
                                    extra_part=name_list[i], side=sides[i],
                                    scale=Vector3(0.1, 0.1, 0.1),
                                    shape_direction=(0, 0, 1))
        my_ctrl.getShape().overrideEnabled.set(1)
        my_ctrl.getShape().overrideColor.set(get_color_from_pos(mcv))

        parent_null = add_null(my_ctrl)
        pm.xform(parent_null, t=mcv_pos, ws=True)
        ctrls.append(my_ctrl)
        parent_nulls.append(parent_null)

    if pm.objExists('skin_anim_grp'):
        pm.parent(ctrls, pm.PyNode('skin_anim_grp'))
    else:
        pm.group(em=True, n='skin_anim_grp')
        pm.parent(ctrls, pm.PyNode('skin_anim_grp'))

    if pm.objExists('anim_grp'):
        pm.parent(pm.PyNode('skin_anim_grp'), pm.PyNode('anim_grp'))
    else:
        pm.group(em=True, n='anim_grp')
        pm.parent(pm.PyNode('skin_anim_grp'), pm.PyNode('anim_grp'))

    for i, c in enumerate(ctrls):
        add_cancel_null(c)
        if skin_joints:
            connect_items(skin_joints[i], c)

    for p in parent_nulls:
        pm.delete(p)
