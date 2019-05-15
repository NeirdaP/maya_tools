import maya.cmds as cmds
import toolPrint

def remove_anim_curves():
    set_ctrl, continu = '', 1
    if cmds.objExists('controls_set'):
        set_ctrl = 'controls_set'
    elif cmds.objExists('anim_set'):
        set_ctrl = 'anim_set'
    else:
        cmds.warning('There\'s no set for controllers !!')
        continu = 0

    if continu:
        cmds.select(set_ctrl, r=True)
        all_ctrl = cmds.ls(sl=True)

        for ctrl in all_ctrl:
            all_attr = cmds.listAttr(ctrl, k=True, u=True, cb=False)
            for at in all_attr:
                curAttr = ctrl + '.' + at
                co = cmds.listConnections(curAttr, d=False, s=True)
                if co:
                    if cmds.nodeType(co[0]) in ['animCurveTA', 'animCurveTL', 'animCurveTT', 'animCurveTU']:
                        cmds.delete(co)