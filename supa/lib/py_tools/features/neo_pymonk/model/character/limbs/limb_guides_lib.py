import maya.cmds as mc

def limb_lib (limb_type) :
    loc_grp = 'loc_grp'
    guide_grp = 'guide_group'
    system_grp = 'system_grp'

    if limb_type == 'arm' :

        segments_names = 'shoulder', 'elbow', 'wrist'
        mc.curve (n= 'arm_crv',d = 1, p = [(0,0,0), (0,1,0)])
        mc.curve (n= 'arm_crv_bs',d = 1, p = [(0,0,0), (0,1,0)])

        axes = 'X', 'Y', 'Z'
        values = 'xValue', 'yValue', 'zValue

        for i, axe in enumerate (axes) :
            mc.connectAttr('shoulder_locShape.worldPosition[0].worldPosition' + side, 'arm_crv_bsShape.controlPoints[0].' + values[i])
            mc.connectAttr ('elbow_locShape.worldPosition[0].worldPosition' + side, 'arm_crv_bsShape.controlPoints[1].' + values [i])
            mc.connectAttr('wrist_locShape.worldPosition[0].worldPosition' + side, 'arm_crv_bsShape.controlPoints[2].' + values[i])

        mc.sphere(n=segments_names[i] + SUFFIX_GUIDE)
