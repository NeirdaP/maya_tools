import maya.cmds as cmds
import maya.mel as mel

import os
import getpass


class minus_setupEyeShader:

    def get_pathShader(self):
        this_path = os.path.dirname(__file__)
        path = ''
        if getpass.getuser() in this_path:
            path = 'M:/KABARET_PROJECTS/MINUS/SYSTEM/TOOLS/CGFX'
        else:
            path = this_path.replace('\\', '/')
            path = path.replace('SETUP/SCRIPTS/python/utilities_lib/commands_utilities/minus_commands', 'CGFX')
        return path

    def declare_eyes_objects(self,
                             anim_eye='',
                             anim_aim='',
                             anim_head='',
                             geo_eye=''
                             ):
        self.anim_eye  = anim_eye
        self.anim_aim  = anim_aim
        self.anim_head = anim_head
        self.geo_eye   = geo_eye
        self.path      = self.get_pathShader()
        self.front     = ''
        self.center    = ''
        self.up        = ''
        self.shader    = '%s_cgfxShader' % self.geo_eye
        self.texture   = self.path + '/Eye.cgfx'

        print(('\nSetup for {0}'.format(self.geo_eye)))
        print(('path folder ', self.path))
        print(('path file  :', self.texture))

    def get_selection(self):
        return cmds.ls(sl=True)

    def write_warning(self, label):
        cmds.warning(label)

    def snap_onAll(self, source, target):
        cmds.delete(cmds.parentConstraint(source, target, mo=False))

    def snap_onT(self, source, target):
        cmds.delete(cmds.pointConstraint(source, target, mo=False))

    def create_shader(self):
        if not cmds.objExists(self.shader):
            # On creer le shader et on l'applique a l'oeil
            shaderSet = self.shader + 'SG'
            cmds.shadingNode('cgfxShader', asShader=True, n=self.shader)
            cmds.sets(n=shaderSet, renderable=True, nss=True, em=True)
            cmds.connectAttr(self.shader + '.outColor', shaderSet + '.surfaceShader', f=True)
            cmds.sets(self.geo_eye, e=True, fe=shaderSet)
            # On applique la texture
            mel.eval('cgfxShader -e -fx "' + self.texture + '" ' + self.shader + ';')
            print(('Creating shader {0}'.format(self.shader)))
        else:
            print('Shader already exists, reconnect it if needed')
            return False

    def copy_attributes(self, source, target, shader):
        all_attr = cmds.listAttr(source, ud=True)
        for attr in all_attr:
            type = cmds.addAttr(source + '.' + attr, q=True, at=True)
            children = cmds.attributeQuery(attr, node=source, lc=True)

            if children:
                for child in children:
                    all_attr.remove(child)

            if not type == 'typed':
                cmds.addAttr(target, ln=attr, at=type)
                if children:
                    for child in children:
                        typ = type[:-1]
                        cmds.addAttr(target, ln=child, at=typ, p=attr)
                    for child in children:
                        cmds.setAttr('%s.%s' % (target, child), e=True, k=True, cb=False)
                else:
                    cmds.setAttr('%s.%s' % (target, attr), e=True, k=True)
                self.copy_attrValuesNLink(source, target, attr)

    def copy_value(self, source, target, attr):
        value = cmds.getAttr('%s.%s' % (source, attr))
        if isinstance(value, list):
            val=value[0]
            cmds.setAttr('%s.%s' % (target, attr), val[0], val[1], val[2])
        else:
            cmds.setAttr('%s.%s' % (target, attr), value)
    def copy_attrValuesNLink(self, source, target, attr):
        self.copy_value(source, target, attr)
        if cmds.objExists('%s.%s' % (self.shader,attr)) or attr == 'CorneaIndexOfRefraction':
            attr_dest = attr
            cmds.connectAttr('%s.%s' % (target, attr), '%s.%s' % (source, attr_dest))
            if attr == 'CorneaIndexOfRefraction':
                attr_dest = 'CorneaRefractIOR'
            cmds.connectAttr('%s.%s' % (target,attr), '%s.%s' % (self.shader,attr_dest))


    def place_locator(self, locator, attr_source):
        values = cmds.getAttr('%s.%s' % (self.geo_eye, attr_source))[0]
        cmds.setAttr('%s.t' % locator, values[0], values[1], values[2])
    def link_posLocator(self, locator, attr_target):
        cmds.connectAttr('%s.t' % locator, '%s.%s' % (self.shader, attr_target), f=True)
        cmds.connectAttr('%s.t' % locator, '%s.%s' % (self.geo_eye, attr_target), f=True)
    def lockHide_attributes(self, obj, list_ud=None):
        keybl = cmds.listAttr(obj, k=True)
        userd = cmds.listAttr(obj, ud=True)
        default = keybl
        highlight = []
        if userd:
            for attr in userd:
                if attr.startswith('Highlight'):
                    highlight.append(attr)
            default = list(set(keybl) - set(userd))
        if list_ud:
            default += list_ud
        if highlight:
            default += highlight
        for attr in default:
            cmds.setAttr('%s.%s' % (obj, attr), l=True, k=False, cb=False)
    def create_setup(self):
        # LOCATORS
        self.front  = cmds.spaceLocator(n='%s_front_loc' % self.geo_eye)[0]
        self.center = cmds.spaceLocator(n='%s_center_loc' % self.geo_eye)[0]
        self.up     = cmds.spaceLocator(n='%s_up_loc' % self.geo_eye)[0]
        self.place_locator(self.front,  'Front')
        self.place_locator(self.center, 'Center')
        self.place_locator(self.up,     'Up')

        # CONTROLLER AIM
        parts_name_aim = self.anim_aim.split('_')
        parts_name_aim.insert(-1, 'shader') # '%s_shader_anim' % self.anim_aim
        self.anim_aim_shader = cmds.circle(n='_'.join(parts_name_aim), r=0.2, ch=False)[0]
        self.snap_onAll(self.anim_aim, self.anim_aim_shader)
        cmds.parent(self.anim_aim_shader, self.anim_aim)
        self.copy_attributes(self.geo_eye, self.anim_aim_shader, self.shader)
        self.lockHide_attributes(self.anim_aim_shader, list_ud=['ShadingScale', 'LocalSpace', 'AxisAsPosition', 'Front0', 'Front1', 'Front2', 'Center0', 'Center1', 'Center2', 'Up0', 'Up1', 'Up2'])

        # SETUP SHADER
        # Creating ref controllers
        grp_base   = cmds.group(n='%s_base_grp' % self.geo_eye, em=True)
        self.snap_onAll(self.anim_eye, grp_base)
        grp_aim    = cmds.group(n='%s_aim_grp' % self.geo_eye, em=True, p=grp_base)
        grp_rotate = cmds.group(n='%s_rotate_grp' % self.geo_eye, em=True, p=grp_aim)
        grp_ref    = cmds.group(n='%s_rotate_ref' % self.geo_eye, em=True, p=grp_rotate)
        self.snap_onAll(self.front, grp_ref)
        # Starting setup
        self.link_posLocator(self.front,  'Front')
        self.link_posLocator(self.center, 'Center')
        self.link_posLocator(self.up,     'Up')
        cmds.parentConstraint(self.anim_eye, grp_base, mo=True)
        cmds.scaleConstraint(self.anim_eye, grp_base, mo=True)
        cmds.aimConstraint(self.anim_aim_shader, grp_aim, mo=True, w=1, aimVector=(0,0,1), upVector=(0,1,0), worldUpType='vector', worldUpVector=(0,1,0))
        cmds.connectAttr('%s.rotate' % self.anim_eye, '%s.rotate' % grp_rotate)
        # Link to locators
        cmds.parentConstraint(grp_ref, self.front, mo=True)
        cmds.parentConstraint(self.anim_eye, self.center, mo=True)
        cmds.parentConstraint(self.anim_head, self.up, mo=True)

        # GLOBAL GRP
        grp_glob = cmds.group(n='%s_setupShader_grp' % self.geo_eye, em=True)
        cmds.parent(self.front, self.center, self.up, grp_base, grp_glob)
        cmds.setAttr('%s.v' % grp_glob, 0)

        # SELECT CONTROLLER
        cmds.select(self.anim_aim_shader, r=True)

        # CHECK FOR SKIN
        skin = mel.eval('findRelatedSkinCluster %s' % self.geo_eye)
        if not skin:
            cmds.warning('%s has no skincluster!!' % self.geo_eye)

    def find_relatedObjects(self, obj_ref):
        list_objects = []
        list_objects.append(obj_ref)
        if obj_ref == 'eye_lft_fk_ctrl' or obj_ref == 'eye_rgt_fk_ctrl':
            list_objects += [obj_ref.replace('_fk_', '_aim_'), 'head_ctrl']
        elif obj_ref == 'l_eye_offset_anim' or obj_ref == 'r_eye_offset_anim':
            list_objects += [obj_ref.replace('_offset_', '_'), 'c_head_anim']

        for obj in list_objects:
            if not cmds.objExists(obj):
                return None

        return list_objects

    def run(self):
        do_setup = self.create_shader()
        if do_setup:
            print('Creating setup and connecting to shader')
            self.create_setup()
            print('DONE\n')