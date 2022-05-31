import maya.cmds as cmds
import pymel.core as pm
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION


def get_name_from_pos(curve_from_msh):
    curve_cvs = pm.ls(curve_from_msh + ".cv[*]", fl=True)
    print(curve_cvs)
    mcv = curve_cvs[2:-2]
    print(mcv)
    mcv_tx = pm.xform(mcv, ws=True, t=True, q=True)[0]
    print(mcv_tx)
    mcv_tx_list = []
    for i in mcv:
        mcv_tx_list.append(pm.xform(i, ws=True, t=True, q=True)[0])

    print(mcv_tx_list)
    sorted_mcv = sorted(mcv_tx_list)
    print(sorted_mcv)
    sorted_mcv_len = len(sorted_mcv)

    if sorted_mcv_len == 1:
        names = ['Mid']

    elif sorted_mcv_len == 3:
        names = ['In', 'Mid', 'Out']

    elif sorted_mcv_len == 5:
        names = ['In_A', 'In_B', 'Mid', 'Out_B', 'Out_A']

    elif sorted_mcv_len == 7:
        names = ['In_A', 'In_B', 'Mid_A' 'Mid_B', 'Mid_C' 'Out_B', 'Out_A']

    elif sorted_mcv_len == 9:
        names = ['In', 'In_A', 'In_B', 'Mid_A' 'Mid_B', 'Mid_C' 'Out_B', 'Out_A', 'Out']

    return names


def get_wire_name_from_type(
        wire_type, mcv, wire_name, extra_part="",  naming_convention=DEFAULT_NAMING_CONVENTION, tolerance=0.0001):
    print("before")
    mcv_tx = pm.xform(mcv, ws=True, t=True, q=True)[0]
    print("after")

    if mcv_tx >= tolerance:
        side = "left"
    elif mcv_tx <= -tolerance:
        side = "right"
    else:
        side = "center"

    if wire_type == "Lip":
        extra_part = None
    else:
        extra_part = mcv.name()
        print(extra_part)

    return naming_convention.get_name(wire_name, "skin_joint", side=side, extra_part=extra_part)


def get_color_from_pos(mcv, tolerance=0.0001):
    mcv_tx = pm.xform(mcv, ws=True, t=True, q=True)[0]
    if mcv_tx >= tolerance:
        color = 6
    elif mcv_tx <= -tolerance:
        color = 13
    else:
        color = 17
    return color


def create_joints(curve_from_msh, wire_name, wire_type):
    curve_cvs = pm.ls(curve_from_msh + ".cv[*]", fl=True)
    middle_cvs = curve_cvs[2:-2]
    skin_joints = []

    wire_name_prefix_l = wire_name.startswith("l_")
    wire_name_prefix_r = wire_name.startswith("r_")
    wire_name_prefix_c = wire_name.startswith("c_")

    if wire_name_prefix_l:
        wire_name_no_prefix = wire_name.replace("l_", "")
    if wire_name_prefix_r:
        wire_name_no_prefix = wire_name.replace("l_", "")
    if wire_name_prefix_c:
        wire_name_no_prefix = wire_name.replace("l_", "")

    name_list = get_name_from_pos(curve_from_msh)
    i = 0
    for mcv in middle_cvs:
        mcv_pos = pm.xform(mcv, query=True, t=True, ws=True)

        pm.select(cl=True)
        tmp_joint_name = get_wire_name_from_type(wire_type, mcv, wire_name_no_prefix, name_list[i])

        parent_name = tmp_joint_name.replace("_skin", "_null")
        my_joint = pm.joint(n=tmp_joint_name)
        pm.xform(my_joint, t=mcv_pos, ws=True)
        parent_joint = pm.duplicate(my_joint, n=parent_name)
        pm.parent(my_joint, parent_joint)
        pm.setAttr(parent_joint + ".visibility", 0)

        skin_joints.append(my_joint)
        i += 1

    pm.select(skin_joints)
    pm.skinCluster(skin_joints, curve_from_msh, tsb=True)


def create_ctrls(curve_from_msh, wire_name, wire_type):
    curve_cvs = pm.ls(curve_from_msh + ".cv[*]", fl=True)
    middle_cvs = curve_cvs[2:-2]

    wire_name_prefix_l = wire_name.startswith("l_")
    wire_name_prefix_r = wire_name.startswith("r_")
    wire_name_prefix_c = wire_name.startswith("c_")

    if wire_name_prefix_l:
        wire_name_no_prefix = wire_name.replace("l_", "")
    if wire_name_prefix_r:
        wire_name_no_prefix = wire_name.replace("l_", "")
    if wire_name_prefix_c:
        wire_name_no_prefix = wire_name.replace("l_", "")

    name_list = get_name_from_pos(curve_from_msh)
    i = 0

    for mcv in middle_cvs:
        mcv_pos = pm.xform(mcv, query=True, t=True, ws=True)

        pm.select(cl=True)
        tmp_ctrl_name = get_wire_name_from_type(wire_type, mcv, wire_name_no_prefix, name_list[i]) + "c"
        my_ctrl = tmp_ctrl_name.replace("_skinc", "_anim")
        print(tmp_ctrl_name)
        parent_name = my_ctrl.replace("_anim", "_anim_null")
        pm.circle(n=my_ctrl)

        pm.setAttr(my_ctrl + "Shape.overrideEnabled", 1)
        pm.setAttr(my_ctrl + "Shape.overrideColor", get_color_from_pos(mcv))

        parent_ctrl = pm.group(my_ctrl, n=parent_name)
        pm.xform(my_ctrl, t=mcv_pos, ws=True)
        pm.parent(my_ctrl, parent_ctrl)

        i += 1
