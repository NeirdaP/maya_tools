# Need to use cgirard template for chenille urticante_d
import maya.cmds
import maya.mel


class minus_setupChenilleUrticante:
    # CONTROLLER
    def create_anim(self, name, parent=None, radius=3):
        anim = maya.cmds.circle(n=name, r=radius, nr=(1, 0, 0), ch=False)[0]
        null = maya.cmds.group(n='%s_null' % name, em=True)
        maya.cmds.parent(anim, null)
        if parent:
            maya.cmds.parent(null, parent)
            maya.cmds.setAttr('%s.t' % null, 0, 0, 0)
            maya.cmds.setAttr('%s.r' % null, 0, 0, 0)
        return [anim, null]

    def create_animWithJoint(self, name, parent=None, radius=3):
        anim, null = self.create_anim(name, parent=parent, radius=radius)
        maya.cmds.select(anim, r=True)
        skin = maya.cmds.joint(n='%s_skin' % name)
        return [anim, null, skin]

    # VIsibility
    def set_visibility(self, list_obj, value=0):
        for obj in list_obj:
            maya.cmds.setAttr('%s.v' % obj, value)

    def rename_shape(self, obj):
        shapes = maya.cmds.listRelatives(obj, s=True)
        names = []
        for i in range(len(shapes)):
            name = '%sShape%s' % (obj, i + 1)
            maya.cmds.rename(shapes[i], name)
            names.append(name)
        return names

    # JOINT
    def create_joint(self, name=None, prefix='skin', needNull=False):
        sel = maya.cmds.ls(sl=True)
        if not name:
            name = '%s_%s' % (sel[-1], prefix)
        jnt = maya.cmds.joint(n=name)
        if needNull:
            null = maya.cmds.duplicate(jnt, n='%s_null' % jnt)
            maya.cmds.parent(jnt, null)
        return jnt

    # SNAP
    def snap(self, source, target):
        maya.cmds.delete(maya.cmds.parentConstraint(source, target, mo=False))

    # ConstraintSwitch
    def create_constraintSwitch(
            self, null, anim, parents, defaultParent, type, isFree='0'):
        """
        amConstraintSwitchesOptions(
            $switchNull,
            $switchAnim,
            $parents,
            $defaultParent,
            $constraintTypes,
            $freeParentMaster )
        """
        all_parents = ''
        for i in range(len(parents)):
            all_parents += '"%s"' % parents[i]
            if not i == (len(parents) - 1):
                all_parents += ','

        toto = (
            'amConstraintSwitchesOptions( "%s", "%s", {%s}, "%s", {"%s"}, 0);'
            % (null, anim, all_parents, defaultParent, type))
        print('\nCOMMANDS == ', toto)
        maya.mel.eval('amSrc(amPath()+"amConstraintSwitch.maya.mel");')
        maya.mel.eval(toto)
        # '$switchNull (string) nom du null qui recupere la contrainte' \
        # '$switchAnim (string) nom de l\'objet qui portera l\'attribut'

    # RIBBON
    def create_ribbon(self):
        """
            maya.mel command == 'amLimbRibbon(
                string $jnts[],
                int $single,
                int $attachedMid,
                string $limbSwitchAnim,
                string $globalScaleMasterAttr)'
        """
        sel = maya.cmds.ls(sl=True)
        command = (
            'amLimbRibbon({"%s", "%s"}, 1, 0, "", "");' % (sel[0], sel[1]))

        maya.mel.eval('amSrc( amPath() +"amLimbRibbon.maya.mel"    );')
        maya.mel.eval(command)

    # POINT ON CURVE INFO
    def create_poci(self, name, shape, driver, position):
        poci = maya.cmds.shadingNode(
            'pointOnCurveInfo', n='%s_poci' % name, au=True)
        maya.cmds.setAttr('%s.turnOnPercentage' % poci, 1)
        maya.cmds.setAttr('%s.parameter' % poci, position)
        maya.cmds.connectAttr(
            '%s.worldSpace[0]' % shape, '%s.inputCurve' % poci)
        maya.cmds.connectAttr('%s.position' % poci, '%s.t' % driver)
        return poci

    # SQUASH
    def add_squash(self, driver, target):
        maya.cmds.select(target, r=True)
        null1 = maya.cmds.group(n='%s_offset' % target)
        null2 = maya.cmds.group(n='%s_null' % null1)

        md_power = maya.cmds.shadingNode(
            'multiplyDivide', n='%s_sqn_md' % target, au=True)
        md_sqrt  = maya.cmds.shadingNode(
            'multiplyDivide', n='%s_sqscl_md' % target, au=True)
        md_scale = maya.cmds.shadingNode(
            'multiplyDivide', n='%s_scl_md' % target, au=True)
        # md_rot   = maya.cmds.shadingNode('multiplyDivide', n='%s_rot_md' % target, au=True)
        # pma      = maya.cmds.shadingNode('plusMinusAverage', n='%s_pvtmv_pma' % target, au=True)

        maya.cmds.setAttr('%s.operation' % md_power, 3)
        maya.cmds.setAttr('%s.input2' % md_power, -0.5, -0.5, -0.5)
        maya.cmds.connectAttr('%s.s' % driver, '%s.input1' % md_power)

        maya.cmds.connectAttr('%s.outputX' % md_power, '%s.input1Y' % md_sqrt)
        maya.cmds.connectAttr('%s.outputX' % md_power, '%s.input2Z' % md_sqrt)
        maya.cmds.connectAttr('%s.outputY' % md_power, '%s.input1X' % md_sqrt)
        maya.cmds.connectAttr('%s.outputY' % md_power, '%s.input1Z' % md_sqrt)
        maya.cmds.connectAttr('%s.outputZ' % md_power, '%s.input2X' % md_sqrt)
        maya.cmds.connectAttr('%s.outputZ' % md_power, '%s.input2Y' % md_sqrt)

        maya.cmds.connectAttr('%s.s' % driver, '%s.input1' % md_scale)
        maya.cmds.connectAttr('%s.output' % md_sqrt, '%s.input2' % md_scale)

        # maya.cmds.connectAttr('%s.r' % driver, '%s.input1' % md_rot)

        # maya.cmds.connectAttr('%s.translate' % driver, '%s.input3D[0]' % pma)
        # maya.cmds.connectAttr('%s.rotatePivot' % driver, '%s.input3D[1]' % pma)
        # maya.cmds.connectAttr('%s.rotatePivotTranslate' % driver, '%s.input3D[2]' % pma)

        maya.cmds.connectAttr('%s.output' % md_scale, '%s.s' % null2)
        # maya.cmds.connectAttr('%s.output3D' % pma, '%s.rotatePivot' % null2)
        # maya.cmds.connectAttr('%s.output3D' % pma, '%s.scalePivot' % null2)
        # maya.cmds.connectAttr('%s.output3D' % pma, '%s.rotatePivot' % null1)
        # maya.cmds.connectAttr('%s.output3D' % pma, '%s.scalePivot' % null1)

    # HIPS
    def hip(self, side, ind):
        anim1 = '%s_paw%s_1_anim' % (side, ind)
        anim2 = '%s_paw%s_2_anim' % (side, ind)
        null1 = '%s_paw%s_1_anim_jnt_null' % (side, ind)
        null2 = '%s_paw%s_2_anim_jnt_null' % (side, ind)
        prnt = maya.cmds.listRelatives(null1, p=True)[0]
        if prnt in list(self.data_hipsParent.keys()):
            self.data_hipsParent[prnt] = self.data_hipsParent[prnt] + [null1]
        else:
            self.data_hipsParent[prnt] = [null1]
        all_c = maya.cmds.listRelatives(anim1, ad=True, type='joint')
        all_c.remove(anim2)
        all_c.remove(null2)

        maya.cmds.delete(all_c)
        # Create Fix
        fix_anim, fix_null = self.create_anim(
            '%s_paw%s_fix_anim' % (side, ind), parent=anim1)
        self.snap(anim2, fix_null)

        maya.cmds.addAttr(fix_anim, ln='fix', at='double', dv=0, min=0, max=1)
        maya.cmds.setAttr('%s.%s' % (fix_anim, 'fix'), e=True, k=True)

        cstrt = maya.cmds.parentConstraint(anim1, fix_anim, null2, mo=True)[0]
        reverse = maya.cmds.shadingNode(
            'reverse', n='%s_fix_reverse' % cstrt, au=True)
        maya.cmds.connectAttr(
            '%s.fix' % fix_anim, '%s.%sW1' % (cstrt, fix_anim))
        maya.cmds.connectAttr('%s.fix' % fix_anim, '%s.inputX' % reverse)
        maya.cmds.connectAttr(
            '%s.outputX' % reverse, '%s.%sW0' % (cstrt, anim1))

        # Parent paw to root
        maya.cmds.parent(null1, 'c_root_anim')
        # Constraint switch
        # self.create_constraintSwitch(fix_null, fix_anim, ['world', 'position', 'traj', 'fly', 'root', prnt], 'root', 'parent')
        # Create Ribbon
        maya.cmds.select(anim1, anim2, r=True)
        self.create_ribbon()

    def hips_modify(self):
        all_hips = maya.cmds.ls('*hip*')
        for obj in all_hips:
            newName = obj.replace('hip', 'paw')
            try:
                maya.cmds.rename(obj, newName)
            except Exception:
                pass

        num_hips = maya.cmds.ls('l_paw*_1_anim')
        self.data_hipsParent = {}
        for ind in range(len(num_hips)):
            ind = ind + 1
            self.hip('l', ind)
            self.hip('r', ind)

    # ARMS
    def arm_mid(self, side, ind):
        skin1 = '%s_arm%s_1_skin' % (side, ind)
        skin2 = '%s_arm%s_2_skin' % (side, ind)
        tip = '%s_arm%s_3_skin_jnt_null' % (side, ind)

        mid1_anim, mid1_null = self.create_anim(
            '%s_arm%s_1_mid_anim' % (side, ind), parent=skin1)
        maya.cmds.select(mid1_anim, r=True)
        mid1_skin = maya.cmds.joint(n='%s_arm%s_1_mid_skin' % (side, ind))

        mid2_anim, mid2_null = self.create_anim(
            '%s_arm%s_2_mid_anim' % (side, ind), parent=skin2)
        maya.cmds.select(mid2_anim, r=True)
        mid2_skin = maya.cmds.joint(n='%s_arm%s_2_mid_skin' % (side, ind))

        val_t1 = maya.cmds.getAttr('%s.tx' % skin2)
        val_t2 = maya.cmds.getAttr('%s.tx' % tip)

        maya.cmds.setAttr('%s.tx' % mid1_null, val_t1 / 2)
        maya.cmds.setAttr('%s.tx' % mid2_null, val_t2 / 2)

    def arms_modify(self):
        num_arms = maya.cmds.ls('l_arm*_switch_anim_null')
        for ind in range(len(num_arms)):
            ind = ind + 1
            self.arm_mid('l', ind)
            self.arm_mid('r', ind)

    # SPINE
    def spine_pointOnCurve(
            self, target, shape1, shape2, position, parent=None, aim=None):
        pos1 = maya.cmds.group(n='%s_pos' % target, em=True, p=parent)
        pos2 = maya.cmds.group(n='%s_aim_pos' % target, em=True, p=parent)

        poci1 = self.create_poci(target, shape1, pos1, position)
        poci2 = self.create_poci('%s_aim' % target, shape2, pos2, position)

        maya.cmds.pointConstraint(pos1, target, mo=True)
        maya.cmds.aimConstraint(
            aim, target, w=1, aimVector=(1, 0, 0), upVector=(0, 1, 0),
            worldUpType='object', worldUpObject=pos2, mo=True)

        return pos1

    def spine_DD(self, start, end, name, system_grp):
        t1 = maya.cmds.xform(start, q=True, ws=True, t=True)
        t2 = maya.cmds.xform(end, q=True, ws=True, t=True)
        shape = maya.cmds.distanceDimension(
            sp=(t1[0], t1[1], t1[2]), ep=(t2[0], t2[1], t2[2]))
        loc_start, loc_end, dd = (
            '%s_loc1' % name, '%s_loc2' % name, '%s_dd' % name)
        maya.cmds.rename('locator1', loc_start)
        maya.cmds.rename('locator2', loc_end)
        maya.cmds.rename('distanceDimension1', dd)

    def spine_allPointOnCurve(
            self, shape1, shape2, system_grp, spine_crv1, spine_crv3):
        spine_all = maya.cmds.ls('c_spine_*_anim_jnt_null')
        pos_aim = ''
        for i in reversed(range(len(spine_all))):
            if self.rotateSpine:
                children = maya.cmds.listRelatives(spine_all[i], c=True)
                maya.cmds.parent(children, w=True)
                maya.cmds.setAttr('%s.r' % spine_all[i], 0, 0, 0)
                maya.cmds.parent(children, spine_all[i])

            spine_anim = spine_all[i].replace('_jnt_null', '')
            try:
                maya.cmds.parentConstraint(
                    spine_anim, self.data_hipsParent[spine_anim][0], mo=True)
                maya.cmds.parentConstraint(
                    spine_anim, self.data_hipsParent[spine_anim][1], mo=True)
            except Exception:
                pass

            transT = float(i) / len(spine_all)
            if not pos_aim:
                aim = spine_crv1
            else:
                aim = pos_aim
            if i == 0:
                transT = 1.0 / (len(spine_all) * 4)
            elif i == (len(spine_all)-1):
                t1 = 1.0 / (len(spine_all) * 4)
                transT = transT - t1
            try:
                maya.cmds.parent(spine_all[i], 'c_root_anim')
            except Exception:
                pass
            pos = self.spine_pointOnCurve(
                spine_all[i],
                shape1, shape2, transT, parent=system_grp, aim=aim)
            pos_aim = pos

            maya.cmds.select(spine_anim, r=True)
            jnt = maya.cmds.joint(n=spine_anim.replace('_anim', ''))
            maya.cmds.parent(jnt, 'c_root_anim')
            maya.cmds.parentConstraint(spine_anim, jnt, mo=True)

        spine_anim = maya.cmds.ls('c_spine_*_anim')
        spine_dd_obj = [spine_crv3, spine_crv1]
        spine_dd_pos = []
        for i in range(len(spine_anim)):
            spine_dd_obj.insert(1, spine_anim[i])

        for obj in spine_dd_obj:
            prnt = maya.cmds.listRelatives(obj, p=True)[0]
            pos = maya.cmds.group(n='%s_dd_pos' % obj, em=True, p=prnt)
            maya.cmds.connectAttr('%s.tz' % obj, '%s.tz' % pos)

            spine_dd_pos.append(pos)

        for i in range(len(spine_anim)):
            skin = spine_anim[i].replace('anim', 'skin')
            prnt = maya.cmds.listRelatives(spine_anim[i], p=True)[0]
            driver = maya.cmds.group(n='%s_squash' % skin, em=True, p=prnt)
            maya.cmds.parentConstraint(spine_anim[i], driver)
            self.add_squash(driver, skin)
            # if i == (len(spine_anim)-1):
            #     maya.cmds.select(spine_anim[i], 'c_neck_1_anim')
            # else:
            #     maya.cmds.select(spine_anim[i], spine_anim[i+1])
            # self.create_ribbon()
            #
            # for j in range(5):
            #     to_delete = 'c_spine_ribbon%s_%s*' % (i+1, j+1)
            #     maya.cmds.delete(to_delete)

    def spine_modify(self, ):
        # GRP
        grp_spine_sytem = maya.cmds.group(
            n='c_spine_system_grp', em=True, p='setup_grp')

        # Ctrl add-on
        pelvis_null = 'c_pelvis_anim_jnt_null'
        neck1_null = 'c_neck_1_anim_jnt_null'

        pelvisRoot_anim, pelvisRoot_null = self.create_anim(
            'c_pelvisRoot_anim', parent='c_root_anim', radius=7)
        neck1Root_anim, neck1Root_null = self.create_anim(
            'c_neck1Root_anim', parent='c_root_anim', radius=16)

        self.snap(pelvis_null, pelvisRoot_null)
        self.snap(neck1_null, neck1Root_null)

        maya.cmds.parent(pelvis_null, pelvisRoot_anim)
        maya.cmds.parent(neck1_null, neck1Root_anim)

        # CURVE
        # joints skin curve
        spine_crv_anim1, spine_crv_null1, spine_crv_skin1 = self.create_animWithJoint('c_spine_crv_01', parent=neck1Root_anim, radius=14)
        spine_crv_anim2, spine_crv_null2, spine_crv_skin2 = self.create_animWithJoint('c_spine_crv_02', parent='c_root_anim', radius=14)
        spine_crv_anim3, spine_crv_null3, spine_crv_skin3 = self.create_animWithJoint('c_spine_crv_03', parent=pelvisRoot_anim, radius=5)
        maya.cmds.pointConstraint(
            spine_crv_anim1, spine_crv_anim3, spine_crv_null2)
        aim_crv2 = maya.cmds.group(n='%s_aim' % spine_crv_null2, em=True, p=spine_crv_null2)
        maya.cmds.parent(aim_crv2, spine_crv_anim1)
        maya.cmds.setAttr('%s.ty' % aim_crv2, 20)
        maya.cmds.pointConstraint(
            spine_crv_anim1, spine_crv_anim3, aim_crv2, mo=True)
        maya.cmds.aimConstraint(
            spine_crv_anim1, spine_crv_null2,
            offset=(0, 0, 0), w=1, aimVector=(1, 0, 0), upVector=(0, 1, 0),
            worldUpType='object', worldUpObject=aim_crv2)
        self.set_visibility([spine_crv_null1, spine_crv_null3])

        # curve
        transT1 = maya.cmds.xform(spine_crv_skin3, q=True, ws=True, t=True)
        transT2 = maya.cmds.xform(spine_crv_skin1, q=True, ws=True, t=True)

        transTM = (
            (transT1[0] + transT2[0]) / 2,
            (transT1[1] + transT2[1]) / 2,
            (transT1[2] + transT2[2]) / 2)
        crv1 = maya.cmds.curve(
            n='c_spine_skin_crv', d=3.0,
            p=(
                (transT1[0], transT1[1], transT1[2]),
                (transTM[0], transTM[1], transTM[2]),
                (transT2[0], transT2[1], transT2[2]),
                (transT2[0], transT2[1], transT2[2])))
        crv2 = maya.cmds.curve(
            n='c_spine_aims_crv', d=3.0,
            p=(
                (transT1[0], transT1[1] + 2, transT1[2]),
                (transTM[0], transTM[1] + 2, transTM[2]),
                (transT2[0], transT2[1] + 2, transT2[2]),
                (transT2[0], transT2[1] + 2, transT2[2])))
        shape1 = self.rename_shape(crv1)[0]
        shape2 = self.rename_shape(crv2)[0]
        maya.cmds.parent(crv1, crv2, grp_spine_sytem)

        maya.cmds.skinCluster(
            spine_crv_skin1, spine_crv_skin2, spine_crv_skin3, crv1, dr=4.0)
        maya.cmds.skinCluster(
            spine_crv_skin1, spine_crv_skin2, spine_crv_skin3, crv2, dr=4.0)

        self.spine_allPointOnCurve(
            shape1, shape2, grp_spine_sytem, spine_crv_anim1, spine_crv_anim3)

    def _run(self, rotateSpine=True):
        self.rotateSpine = rotateSpine

        self.hips_modify()
        self.arms_modify()
        self.spine_modify()
