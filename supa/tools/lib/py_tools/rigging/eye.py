import maya.cmds as mc
from supa.tools.lib.py_tools.maya import constraint
reload(constraint)


def create_super_master_from_offset_anim(offset_anim):
    """."""
    short_name = offset_anim.split('|')[-1]
    super_master = mc.spaceLocator(
        p=[0, 0, 0], name='{}_super_master'.format(short_name))[0]
    matrix = mc.xform(offset_anim, q=True, ws=True, matrix=True)
    mc.xform(super_master, ws=True, matrix=matrix)
    return super_master


def patch_eye(
        offset_anim='joint1__offset_anim',
        lattice='joint1__ffdLattice',
        aim_pos_off_nulll='joint1__aim_position_offset_null',
        anim_grp='joint1__anim_grp'):
    """Patch an eye gneerated with amNurbsEye (MEL)."""
    mc.undoInfo(openChunk=True)
    try:
        super_master = create_super_master_from_offset_anim(offset_anim)
        for follower in (lattice, aim_pos_off_nulll, anim_grp):
            for constraint_type in ('parent', 'scale'):
                constraint.create_constraint(
                    [super_master],
                    follower,
                    constraint_type,
                    maintainOffset=True)
    finally:
        mc.undoInfo(closeChunk=True)
    return True
