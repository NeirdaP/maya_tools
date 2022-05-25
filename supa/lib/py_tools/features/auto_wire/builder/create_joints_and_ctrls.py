import maya.cmds as cmds
import pymel.core as pm
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION


def get_wire_name_from_type(
        wire_type, mcv, wire_name, naming_convention=DEFAULT_NAMING_CONVENTION, tolerance=0.0001):
    mcv_tx = pm.xform(mcv, ws=True, t=True, q=True)[0]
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


def create_joints(curve_from_msh, wire_name, wire_type):
    curve_cvs = pm.ls(curve_from_msh + ".cv[*]", fl=True)
    middle_cvs = curve_cvs[2:-2]
    print(curve_cvs)
    skin_joints = []

    for mcv in middle_cvs:
        mcv_pos = pm.xform(mcv, query=True, t=True, ws=True)

        pm.select(cl=True)
        # tmp_joint_name = naming_convention.get_name(wire_name, "skin_joint", side=side)
        tmp_joint_name = get_wire_name_from_type(wire_type, mcv, wire_name)
        parent_name= tmp_joint_name.replace("_skin","_null")
        my_joint = pm.joint(n=tmp_joint_name)
        pm.xform(my_joint, t=mcv_pos, ws=True)
        parent_joint = pm.duplicate(my_joint, n=parent_name)
        pm.parent(my_joint, parent_joint)

        skin_joints.append(my_joint)


    pm.select(skin_joints)
    print((skin_joints))
    pm.skinCluster(skin_joints, curve_from_msh, tsb=True)
