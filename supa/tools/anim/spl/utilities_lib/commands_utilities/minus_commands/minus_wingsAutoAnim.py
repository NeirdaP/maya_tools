import maya.cmds as cmds

class minus_wingsAutoAnim:
    def __init__(self):
        self.anim_fly = 'c_fly_anim'

    def name_animOffset(self, obj):
        return obj + '_autoAnim_offset'
    def name_animRef(self, obj):
        return obj + '_autoAnim_ref'

    def create_autoAnimOffset(self, target):
        name_offset = self.name_animOffset(target)
        name_ref    = self.name_animRef(target)
        children = cmds.listRelatives(target, c=True, f=True)
        shapes = cmds.listRelatives(target, s=True, f=True)
        children_clean = list(set(children) - set(shapes))
        if not cmds.objExists(name_offset):
            cmds.group(n=name_offset, em=True, p=target)
            cmds.parent(children_clean, name_offset)
        if not cmds.objExists(name_ref):
            cmds.group(n=name_ref, em=True, p=target)

    def create_attrTitle(self, obj, label):
        cmds.addAttr(obj, ln=label, at='enum', en='######:')
        cmds.setAttr('%s.%s' % (obj, label), e=True, cb=True)

    def create_attrDouble(self, obj, label, dv=0, min=0, max=0):
        cmds.addAttr(obj, ln=label, at='double', dv=dv)
        cmds.setAttr('%s.%s' % (obj, label), e=True, k=True)
        if min or max:
            cmds.addAttr('%s.%s' % (obj, label), e=True, min=min, max=max)

    def create_attributes(self, l_autoAnim_ref, r_autoAnim_ref):
        self.create_attrTitle(self.anim_fly, 'wingsAutoAnim')
        self.create_attrDouble(self.anim_fly, 'lWingAnim', min=0, max=1)
        self.create_attrDouble(self.anim_fly, 'rWingAnim', min=0, max=1)
        # autoMin/Max
        for obj in [self.anim_fly, l_autoAnim_ref, r_autoAnim_ref]:
            self.create_attrDouble(obj, 'autoAnimMin', dv=-10)
            self.create_attrDouble(obj, 'autoAnimMax', dv=10)

        cmds.connectAttr('%s.autoAnimMin' % self.anim_fly, '%s.autoAnimMin' % l_autoAnim_ref)
        cmds.connectAttr('%s.autoAnimMin' % self.anim_fly, '%s.autoAnimMin' % r_autoAnim_ref)
        cmds.connectAttr('%s.autoAnimMax' % self.anim_fly, '%s.autoAnimMax' % l_autoAnim_ref)
        cmds.connectAttr('%s.autoAnimMax' % self.anim_fly, '%s.autoAnimMax' % r_autoAnim_ref)

    def link_rotate(self, side, target):
        blender1 = cmds.shadingNode('blendColors', n=target + '_blend1', au=True)
        blender2 = cmds.shadingNode('blendColors', n=target + '_blend2', au=True)

        cmds.connectAttr('%s.open' % target, '%s.blender' % blender1)
        cmds.connectAttr('%s.%sWingAnim' % (self.anim_fly, side), '%s.color1B' % blender1)
        cmds.setAttr('%s.color2B' % blender1, 0)

        cmds.connectAttr('%s.outputB' % blender1, '%s.blender' % blender2)
        cmds.connectAttr('%s.rotateZ' % self.name_animRef(target),  '%s.color1B' % blender2)
        cmds.setAttr('%s.color2B' % blender2, 0)
        cmds.connectAttr('%s.outputB' % blender2, '%s.rotateZ' % self.name_animOffset(target))

    def expr_rotate(self, target):
        expr  = cmds.shadingNode('expression',   n=target + '_exprR', au=True)
        label = '{\n$val_max = %s.autoAnimMax;' % self.name_animRef(target)
        label = label + '\n$val_min = %s.autoAnimMin;' % self.name_animRef(target)
        label = label + '\n$frame = frame;'
        label = label + '\n$val_rotatZ = 0;'
        label = label + '\nif ($frame % 2)'
        label = label + '\n{\n\t%s.rotateZ = $val_max;\n}' % self.name_animRef(target)
        label = label + '\nelse'
        label = label + '\n{\n\t%s.rotateZ = $val_min;\n}' % self.name_animRef(target)
        label = label + '\n}'

        cmds.expression(expr, e=True, s=label, o=self.name_animRef(target), ae=1, uc='all')

    def patch_offset(self, side):
        offset = "%s_wing_1_anim_autoAnim_offset" % side
        ref    = "%s_wing_1_anim_autoAnim_ref" % side
        anim   = "%s_wing_1_anim" % side
        prnt  = cmds.listRelatives(anim, p=True)[0]
        jnts   = cmds.listRelatives(offset, c=True)

        try:
            cmds.parent(jnts, anim)
            cmds.parent(offset, ref, prnt)
            cmds.parent(anim, offset)
        except:
            pass

    def run(self):
        anim_l_wing = 'l_wing_1_anim'
        anim_r_wing = 'r_wing_1_anim'
        if cmds.objExists(self.name_animOffset(anim_l_wing)) and cmds.objExists(self.name_animOffset(anim_r_wing)):
            self.patch_offset('l')
            self.patch_offset('r')
        else:
            self.create_autoAnimOffset(anim_l_wing)
            self.create_autoAnimOffset(anim_r_wing)

            self.create_attributes(self.name_animRef(anim_l_wing), self.name_animRef(anim_r_wing))

            self.link_rotate(anim_l_wing[0], anim_l_wing)
            self.link_rotate(anim_r_wing[0], anim_r_wing)

            self.expr_rotate(anim_l_wing)
            self.expr_rotate(anim_r_wing)
