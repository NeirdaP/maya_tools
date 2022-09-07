class setup_grappeDeBallons:
    '''
    mel.eval('T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/SETUP/amSrc.mel')
    '''
    def __init__(self):
        import maya.cmds, maya.mel
        self.cmds = maya.cmds
        self.mel  = maya.mel

    def get_centerFromBBox(self, entity):
        '''
        return center point of an entity : an object, a selection of vertices or faces...
        :param entity:
        obj or selection
        :return:
        transform values in worldspace as a vector
        '''
        bbox = self.cmds.exactWorldBoundingBox(entity)
        x = (bbox[0] + bbox[3]) / 2
        y = (bbox[1] + bbox[4]) / 2
        z = (bbox[2] + bbox[5]) / 2
        return (x,y,z)

    def create_anim(self, name, shapeType, size, transform):
        '''
        command mel : 'amSrc(amPath()+"amCreateObject.mel"); amCreateSizedObject(%s, <<%s,%s,%s>>, %s, %s, %s, %s);'
        arguments   : str(type object), str(vector axis), float(width), float($height), float($depth), str(name)
        type object : arrow roundArrow arrow2 arrow4 circle sphere halfMoon hand fingers square shiftedSquare cube shiftedGoldenCube pin pin4 fly google
        :param basename:
        :return:
        '''
        # create anim controller
        axis = '<<1.0,0.0,0.0>>'
        text_eval = 'amSrc(amPath()+"amCreateObject.mel"); amCreateSizedObject("%s", %s, %s, %s, %s, "%s");' % (shapeType, axis, size, size, size, name)
        self.mel.eval('source "T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/SETUP/amSrc.mel";')
        self.mel.eval(text_eval)
        # create null for anim controller and aplly transform
        null   = self.cmds.group(n=name + '_null', em=True)
        offset = self.cmds.group(n=name + '_offset', em=True, p=null)
        self.cmds.parent(name, offset)
        self.cmds.xform(null, ws=True, t=(transform[0], transform[1], transform[2]))

        return null

    def orient_anim(self, target, aim=None):
        if aim:
            ## Aim controlleur to an object (usually child object)
            obj_tmp = self.cmds.group(n='minus_setupBallons_tmp', em=True)
            # Snap obj_tmp to aim object
            self.cmds.delete(self.cmds.pointConstraint(aim, obj_tmp, mo=False))
            # Lock aim object in place
            self.cmds.pointConstraint(obj_tmp, aim, mo=False)
            # aim target to aim
            self.cmds.delete(self.cmds.aimConstraint(aim, target, offset=(0,0,0), w=1, aimVector=(1,0,0), upVector=(0,1,0), worldUpType='scene'))
            # delete obj_tmp
            self.cmds.delete(obj_tmp)
        else:
            ## orient obj (usually child object of a controller) like its parent
            self.cmds.setAttr(target + '.r', 0, 0, 0)

    def create_snappedJoint(self, snapper, name):
        self.cmds.select(snapper, r=True)
        jnt = self.cmds.joint(n=name)
        self.cmds.setAttr(jnt + '.v', 0)
        return jnt

    def change_shapeColor(self, obj, numColor):
        shapes = self.cmds.listRelatives(obj, c=True, s=True)
        for s in shapes:
            self.cmds.setAttr(s + '.overrideEnabled', 1)
            self.cmds.setAttr(s + '.overrideColor', numColor)

    def setup_oneBalloon(self, basename, data_transform):
        '''
        Create anim controller for one balloon : base_anim, balloon, 2 mid_control for the rope
        :param basename:
        :return:
        '''
        # NAMES
        anim_base01  = '_'.join([basename, 'base01', 'anim'])
        anim_base02  = '_'.join([basename, 'base02', 'anim'])
        anim_mid01   = '_'.join([basename, 'mid01',  'anim'])
        anim_mid02   = '_'.join([basename, 'mid02',  'anim'])
        anim_balloon = '_'.join([basename, 'ballon', 'anim'])

        # group base
        grp_base = self.cmds.group(n='_'.join([basename, 'anim', 'grp']), em=True)

        # base controller
        base01_null  = self.create_anim(anim_base01, 'square', '20', data_transform['base'])
        base02_null  = self.create_anim(anim_base02, 'square', '50', data_transform['balloon'])

        # ballon controller
        balloon_null = self.create_anim(anim_balloon, 'shiftedGoldenCube', '250', data_transform['balloon'])
        self.cmds.parent(balloon_null, anim_base02)

        self.orient_anim(base01_null, base02_null)
        self.cmds.parent(base02_null, anim_base01)
        self.orient_anim(base02_null)

        # The system will be based on a single chain ik system
        # create joints for ikHandle
        jnt_base01 = self.create_snappedJoint(base01_null, '_'.join([basename, 'base01', 'ik_jnt']))
        jnt_base02 = self.create_snappedJoint(base02_null, '_'.join([basename, 'base02', 'ik_jnt']))
        self.cmds.parent(jnt_base02, jnt_base01)

        self.cmds.select(jnt_base01, r=True)
        self.cmds.select(jnt_base02, tgl=True)
        ik = self.cmds.ikHandle(n='_'.join([basename, 'ikHandle']), solver='ikSCsolver')  ## returns [ikHandle, effector]
        ik[1] = self.cmds.rename(ik[1], '_'.join([basename, 'ikeffector']))
        self.cmds.parent(jnt_base01, anim_base01)
        self.cmds.parent(ik[0], anim_base02)
        self.cmds.setAttr(ik[0] + '.v', 0) # we do not want to see the ikHandle

        self.cmds.parentConstraint(jnt_base02, balloon_null, mo=True)
        # Mid controllers
        # Create 2 mid controllers, placed between the base of the roper and the base of the balloon
        # create snappers first
        distance_total = self.cmds.getAttr(base02_null + '.tx')
        grp_mid01_snap = self.cmds.group(n=anim_mid01 + '_snap', em=True, p=jnt_base01)
        grp_mid02_snap = self.cmds.group(n=anim_mid02 + '_snap', em=True, p=jnt_base01)
        self.cmds.setAttr(grp_mid01_snap + '.tx', (distance_total / 3.0))
        self.cmds.setAttr(grp_mid02_snap + '.tx', (distance_total * 2/ 3.0))

        # create the controllers
        mid01_null = self.create_anim(anim_mid01, 'square', '10', data_transform['base'])
        mid02_null = self.create_anim(anim_mid02, 'square', '10', data_transform['base'])
        self.cmds.parent(mid01_null, mid02_null, anim_base01)

        # Constraint the mid controllers to their snappers
        self.cmds.parentConstraint(grp_mid01_snap, mid01_null, mo=False)
        self.cmds.parentConstraint(grp_mid02_snap, mid02_null, mo=False)

        self.cmds.parent(base01_null, grp_base)

        # create joint skin : 4 for the rope, 1 for the ballon
        skin_rope1   = self.create_snappedJoint(jnt_base01,   '_'.join([basename, 'base01', 'skin']))
        skin_rope2   = self.create_snappedJoint(jnt_base02,   '_'.join([basename, 'base02', 'skin']))
        skin_rope3   = self.create_snappedJoint(anim_mid01,   '_'.join([basename, 'mid01', 'skin']))
        skin_rope4   = self.create_snappedJoint(anim_mid02,   '_'.join([basename, 'mid02', 'skin']))
        skin_balloon = self.create_snappedJoint(anim_balloon, '_'.join([basename, 'balloon', 'skin']))

        # create a set for skin_joints
        set_skin = 'balloons_skin_set'
        if not self.cmds.objExists(set_skin):
            self.cmds.sets(n=set_skin, em=True)
        for skn in [skin_rope1, skin_rope2, skin_rope3, skin_rope4, skin_balloon]:
            self.cmds.sets(skn, add=set_skin)

        # color anim shapes
        data_color = {anim_base01:14, anim_base02:14, anim_mid01:20, anim_mid02:20, anim_balloon:17}
        for anim in list(data_color.keys()):
            self.change_shapeColor(anim, data_color[anim])