import maya.cmds as cmds
import pymel.core as pm
from smks_core.rigging import create
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging import rig_tools

def get_sorted_mcv_list(mcv):
    mcv_tx_list = []
    mcv_tx_dict = {}

    for cv in mcv:
        tx = abs(pm.xform(cv, ws=True, t=True, q=True)[0])
        mcv_tx_list.append(tx)
        mcv_tx_dict[tx] = cv

    sorted_mcv_tx_list = sorted(mcv_tx_list)
    sorted_mcvs = [mcv_tx_dict.get(tx) for tx in sorted_mcv_tx_list]

    print("mcv:{}".format(mcv))
    print("sorted_mcv_list:{}".format(sorted_mcvs))
    print("mcv_tx_list:{}".format(mcv_tx_list))
    print("sorted_mcv_tx_list:{}".format(sorted_mcv_tx_list))

    sorted_mcv_len = len(sorted_mcvs)
    if len(mcv) != len(sorted_mcvs):
        raise IndexError('Unexpected lengths for sorted_mcv{} and mcv{}'.format(len(sorted_mcvs), len(mcv)))

    return sorted_mcvs

def get_name_from_pos(sorted_mcvs):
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


    if len(names) != len(sorted_mcvs):
        raise IndexError('Unexpected lengths for name{} and mcv{}'.format(len(names), len(sorted_mcvs)))
    return names

def get_side_from_cvs_pos(mcv, tolerance=0.0001):
    sides = []
    for cv in mcv:
        mcv_tx = pm.xform(cv, ws=True, t=True, q=True)[0]

        if mcv_tx >= tolerance:
            side = "left"
        elif mcv_tx <= -tolerance:
            side = "right"
        else:
            side = "center"
        sides.append(side)

    return sides


# def get_wire_name_from_type(
#         wire_type, mcv, wire_name, item_type, extra_part="",
#         naming_convention=DEFAULT_NAMING_CONVENTION):
#
#     side = get_side_from_pos(mcv)
#     extra_part = None if wire_type in ("Lip", ) else extra_part
#
# return naming_convention.get_name(wire_name, item_type, side=side,
#                                       extra_part=extra_part)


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
            # return wire_name.replace(side_prefix, '')
    # return wire_name


def get_middle_cvs(curve_from_msh, wire_name):
    check_wire_name(wire_name)

    # recuperation des CVs intermediaires (tout sauf extremites)
    curve_cvs = pm.ls(curve_from_msh + ".cv[*]", fl=True)
    middle_cvs = curve_cvs[2:-2]
    return middle_cvs


def create_joints(curve_from_msh, wire_name, wire_type):
    middle_cvs = get_middle_cvs(curve_from_msh, wire_name)
    sorted_middle_cvs = get_sorted_mcv_list(middle_cvs)
    name_list = get_name_from_pos(sorted_middle_cvs)
    sides = get_side_from_cvs_pos(sorted_middle_cvs)

    if len(sorted_middle_cvs) != len(name_list):
        raise IndexError('Unexpected lenghts for middle_cvs{} and name_list{}'.format(len(sorted_middle_cvs),
                                                                                      len(name_list)))

    # Creation des skin_joints et des parent nulls
    skin_joints = []

    for i, mcv in enumerate(sorted_middle_cvs):
        mcv_pos = pm.xform(mcv, query=True, t=True, ws=True)

        pm.select(cl=True)
        print('iiiiiiiiiiiiiii')
        print(i)
        print len(sorted_middle_cvs)
        # tmp_joint_name = get_wire_name_from_type(wire_type, mcv,
        #                                          wire_name,
        #                                          item_type='skin_joint',
        #                                          extra_part=name_list[i])

        my_joint = create.joint(wire_name, extra_part=name_list[i], side=sides[i])
        # my_joint = pm.joint(n=tmp_joint_name)
        pm.xform(my_joint, t=mcv_pos, ws=True)

        parent_null = rig_tools.add_null(my_joint)
        # parent_name = tmp_joint_name.replace("_skin", "_null")
        # parent_joint = pm.duplicate(my_joint, n=parent_name)[0]
        # pm.parent(my_joint, parent_joint)
        pm.setAttr(parent_null + ".visibility", 0)

        skin_joints.append(my_joint)


    # Creation du skinCluster
    pm.select(skin_joints)
    pm.skinCluster(skin_joints, curve_from_msh, tsb=True)

    return skin_joints

def create_ctrls(curve_from_msh, wire_name, wire_type, skin_joints):

    middle_cvs = get_middle_cvs(curve_from_msh, wire_name)
    sorted_middle_cvs = get_sorted_mcv_list(middle_cvs)
    name_list = get_name_from_pos(sorted_middle_cvs)
    sides = get_side_from_cvs_pos(sorted_middle_cvs)
    ctrls = []

    for i, mcv in enumerate(sorted_middle_cvs):
        mcv_pos = pm.xform(mcv, query=True, t=True, ws=True)
        pm.select(cl=True)
        # my_ctrl_name = get_wire_name_from_type(wire_type, mcv,
        #                                   # wire_name_no_prefix,
        #                                   wire_name,
        #                                   item_type="controller",
        #                                   extra_part=name_list[i])
        # my_ctrl = tmp_ctrl_name.replace("_skinc", "_anim")
        my_ctrl = create.controller(core_name=wire_name, shape_preset='Square',extra_part=name_list[i], side=sides[i],
                                    scale=(0.1, 0.1, 0.1), shape_direction=(0, 0, 1))
        # pm.rename(my_ctrl+"_anim", my_ctrl)
        # pm.select(my_ctrl.getCVs())
        my_ctrl.getShape().overrideEnabled.set(1)
        my_ctrl.getShape().overrideColor.set(get_color_from_pos(mcv))

        parent_null = rig_tools.add_null(my_ctrl)
        # parent_name = my_ctrl.replace("_anim", "_anim_null")
        # parent_ctrl = pm.group(my_ctrl, n=parent_name)
        # pm.parent(my_ctrl, parent_ctrl)
        pm.xform(parent_null, t=mcv_pos, ws=True)

        ctrls.append(my_ctrl)

    for i, c in enumerate(ctrls):
        rig_tools.add_cancel_null(c)
        if skin_joints:
            rig_tools.connect_items(skin_joints[i], c)
