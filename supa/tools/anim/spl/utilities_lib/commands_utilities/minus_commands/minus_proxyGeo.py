import maya.cmds

class minus_proxyGeo:
    def lock_transform(self, obj):
        all_attr = maya.cmds.listAttr(obj, k=True)
        for at in all_attr:
            maya.cmds.setAttr('%s.%s' % (obj, at), e=True, l=True)

    def connect_vis(self, obj, node, term, ind='', connect=True):
        if not maya.cmds.objExists(node):
            maya.cmds.shadingNode('condition', n=node, au=True)
            maya.cmds.connectAttr('walk_ctrl.globalGeoVis', '%s.firstTerm' % node)
            maya.cmds.setAttr('%s.secondTerm' % node, term)
            maya.cmds.setAttr('%s.colorIfTrueR' % node, 1)
            maya.cmds.setAttr('%s.colorIfFalseR' % node, 0)
            maya.cmds.connectAttr('%s.outColorR' % node, '%s.input2%s' % (self.mod_vis_MD, ind))
        if connect:
            maya.cmds.connectAttr('%s.output%s' % (self.mod_vis_MD, ind), '%s.v' % obj)

    def cox(self):
        if not maya.cmds.objExists('walk_ctrl.globalGeoVis'):
            maya.cmds.addAttr('walk_ctrl', ln='geoVis', at='enum', en='######:')
            maya.cmds.setAttr('walk_ctrl.geoVis', e=True, cb=True)

            maya.cmds.addAttr('walk_ctrl', ln='globalGeoVis', at='enum', en='HIGH:LOW:None:')
            maya.cmds.setAttr('walk_ctrl.globalGeoVis', e=True, k=True)

            maya.cmds.addAttr('walk_ctrl', ln='wingsVis', at='bool')
            maya.cmds.setAttr('walk_ctrl.wingsVis', e=True, k=True)

            self.mod_vis_MD = maya.cmds.shadingNode('multiplyDivide', n='mod_vis_MD', au=True)
            maya.cmds.connectAttr('walk_ctrl.modVis', '%s.input1X' % (self.mod_vis_MD,))
            maya.cmds.connectAttr('walk_ctrl.modVis', '%s.input1Y' % (self.mod_vis_MD,))


        c_loc = maya.cmds.ls('C_*_loc')[0]
        self.connect_vis(c_loc, 'geo_high_vis_cond', 0, ind='X')

        version = 1
        controllers = {}

        if version == 1:
            controllers = {
                'root': 'root_ctrl',
                'head': 'head_ctrl',
                'l_elytra':'wing_lft_elytra_ctrl',
                'r_elytra':'wing_rgt_elytra_ctrl',
                'l_wing':'wing_lft_sub_ctrl',
                'r_wing':'wing_rgt_sub_ctrl',
                'l_eye': 'eye_lft_fk_ctrl',
                'r_eye': 'eye_rgt_fk_ctrl'
            }

        dict_proxy = {
            'corps_proxy':controllers['root'],
            'tete_proxy': controllers['head'],
            'l_elytra_proxy': controllers['l_elytra'],
            'r_elytra_proxy': controllers['r_elytra'],
            'l_wing_proxy': controllers['l_wing'],
            'r_wing_proxy': controllers['r_wing'],
            'l_eye_proxy': controllers['l_eye'],
            'r_eye_proxy': controllers['r_eye']
        }

        for proxy, anim in list(dict_proxy.items()):
            maya.cmds.parent(proxy, anim)
            if not 'wing' in proxy:
                self.connect_vis(proxy, 'geo_low_vis_cond', 1, ind='Y')
                self.lock_transform(proxy)
            else:
                self.connect_vis(proxy, 'geo_low_vis_cond', 1, connect=False)
                md   = maya.cmds.shadingNode('multiplyDivide', n='%s_vis_MD' % proxy, au=True)
                cond = maya.cmds.shadingNode('condition', n='%s_vis_cond' % proxy, au=True)
                maya.cmds.connectAttr('walk_ctrl.wingsVis', '%s.input1X' % md)
                maya.cmds.connectAttr('geo_low_vis_cond.outColorR', '%s.input2X' % md)

                maya.cmds.connectAttr('%s.outputX' % md, '%s.firstTerm' % cond)
                maya.cmds.setAttr('%s.secondTerm' % cond, 1)
                maya.cmds.setAttr('%s.colorIfTrueR' % cond, 1)
                maya.cmds.setAttr('%s.colorIfFalseR' % cond, 0)
                maya.cmds.connectAttr('%s.outColorR' % cond, '%s.v' % proxy)


        # if not maya.cmds.objExists('ADD_RIG'):
        #     pos_loc = maya.cmds.ls('POS_*_LOC')[0]
        #     maya.cmds.group(n='ADD_RIG', em=True, p=pos_loc)
        #     maya.cmds.setAttr('AAD_RIG.inheritsTransform', 0)
        #
        # grp_proxy = 'proxy_grp'
        # if not maya.cmds.objExists(grp_proxy):
        #     maya.cmds.group(n=grp_proxy, em=True, p='ADD_RIG')
        #
        # for side in ['l', 'r']:
        #     for i in range(1,4):
        #         geo1 = '%s_leg%s_1_proxy' % (side, i)
        #         geo2 = '%s_leg%s_2_proxy' % (side, i)
        #         geo3 = '%s_leg%s_3_proxy' % (side, i)
        #         maya.cmds.parent(geo1, geo2, geo3, grp_proxy)
        #
        #         maya.cmds.parentConstraint(geo1.replace('proxy', 'ribbonJnt'), geo1, mo=True)
        #         maya.cmds.parentConstraint(geo2.replace('proxy', 'ribbonJnt'), geo2, mo=True)
        #         maya.cmds.parentConstraint('%s_foot%s_skin' % (side, i), geo3, mo=True)
        #
        #         maya.cmds.scaleConstraint(geo1.replace('1_proxy', 'ribbon1_5_skin'), geo1, mo=True)
        #         maya.cmds.scaleConstraint(geo2.replace('2_proxy', 'ribbon2_5_skin'), geo2, mo=True)
        #         maya.cmds.scaleConstraint('%s_foot%s_skin' % (side, i), geo3, mo=True)
        #
        #         for g in [geo1, geo2, geo3]:
        #             self.connect_vis(g, 'geo_low_vis_cond', 1)
        #             self.lock_transform(g)