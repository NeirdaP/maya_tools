import maya.cmds as cmds

class minus_wingsOpenAttribute:
    def __init__(self):
        self.prefix = 'smks'
        self.attr_elytraOpenL, self.attr_elytraOpenR = self.prefix + '_lElytraIsOpen',   self.prefix + '_rElytraIsOpen'
        self.attr_wingOpenL,   self.attr_wingOpenR   = self.prefix + '_lWingIsOpen',     self.prefix + '_rWingIsOpen'
        self.attr_wingFlapL,   self.attr_wingFlapR   = self.prefix + '_lWingIsFlapping', self.prefix + '_rWingIsFlapping'
        self.attr_wingMatrixL, self.attr_wingMatrixR = self.prefix + '_lWingMatrix', self.prefix + '_rWingMatrix'
        self.c_loc = ''


    def add_attribute(self, obj, name):
        cmds.addAttr(obj, ln=name, at='double', dv=0, min=0, max=1)
        cmds.setAttr('%s.%s' % (obj, name), e=True, k=True)

    def add_attributeMatrix(self, obj, name):
        cmds.addAttr(obj, ln=name, at='matrix')

    def get_controllersElytra(self):
        if cmds.objExists('c_fly_anim'):
            self.fly_anim = 'c_fly_anim'
            self.elytra_L_anim = 'l_elytra_1_anim'
            self.elytra_R_anim = 'r_elytra_1_anim'
        elif cmds.objExists('fly_ctrl'):
            self.fly_anim = 'fly_ctrl'
            self.elytra_L_anim = 'wing_lft_elytra_ctrl'
            self.elytra_R_anim = 'wing_rgt_elytra_ctrl'

        if cmds.objExists(self.fly_anim) and cmds.objExists(self.elytra_L_anim) and cmds.objExists(self.elytra_R_anim):
            return True
        else:
            return False

    def get_controllersWing(self):
        if cmds.objExists('c_fly_anim'):
            self.fly_anim = 'c_fly_anim'
            self.wing_L_anim = 'l_wing_1_anim'
            self.wing_R_anim = 'r_wing_1_anim'
        elif cmds.objExists('fly_ctrl'):
            self.fly_anim = 'fly_ctrl'
            self.wing_L_anim = 'wing_lft_wing_ctrl'
            self.wing_R_anim = 'wing_rgt_wing_ctrl'

        if cmds.objExists(self.fly_anim) and cmds.objExists(self.wing_L_anim) and cmds.objExists(self.wing_R_anim):
            return True
        else:
            return False

    def get_controllersForWingMatrix(self):
        if cmds.objExists('c_fly_anim'):
            self.fly_anim = 'c_fly_anim'
            self.wing_L_anim = 'l_wing_1_skin'
            self.wing_R_anim = 'r_wing_1_skin'
        elif cmds.objExists('fly_ctrl'):
            self.fly_anim = 'fly_ctrl'
            self.wing_L_anim = 'wing_lft_sub_ctrl'
            self.wing_R_anim = 'wing_rgt_sub_ctrl'

        if cmds.objExists(self.wing_L_anim) and cmds.objExists(self.wing_R_anim):
            return True
        else:
            return False


    def add_attributOnElytra(self):
        self.add_attribute(self.c_loc, self.attr_elytraOpenL)
        self.add_attribute(self.c_loc, self.attr_elytraOpenR)

        cmds.connectAttr('%s.open' % self.elytra_L_anim, '%s.%s' % (self.c_loc, self.attr_elytraOpenL))
        cmds.connectAttr('%s.open' % self.elytra_R_anim, '%s.%s' % (self.c_loc, self.attr_elytraOpenR))

    def add_attributOnWings(self):
        self.add_attribute(self.c_loc, self.attr_wingOpenL)
        self.add_attribute(self.c_loc, self.attr_wingOpenR)
        self.add_attribute(self.c_loc, self.attr_wingFlapL)
        self.add_attribute(self.c_loc, self.attr_wingFlapR)

        cmds.connectAttr('%s.open' % self.wing_L_anim, '%s.%s' % (self.c_loc, self.attr_wingOpenL))
        cmds.connectAttr('%s.open' % self.wing_R_anim, '%s.%s' % (self.c_loc, self.attr_wingOpenR))

        self.add_flappingAttribute(self.wing_L_anim, self.attr_wingFlapL)
        self.add_flappingAttribute(self.wing_R_anim, self.attr_wingFlapR)

    def add_flappingAttribute(self, anim, attribut):
        attributFlap = ''
        if anim.startswith('l_') or anim.startswith('r_'):
            attributFlap = '%sWingAnim' % anim[0]
        elif 'lft' in anim or 'rgt' in anim:
            parts = anim.split('_')
            attributFlap = 'Wing%sAnim' % parts[1].title()
            if not cmds.objExists('%s.%s' % (self.fly_anim, attributFlap)):
                attributFlap = 'w' + attributFlap[1:]

        md_name = '%s_flap_mdl' % attribut
        if not cmds.objExists(md_name):
            cmds.shadingNode('multDoubleLinear', n=md_name, au=True)
        cmds.connectAttr('%s.%s' % (self.fly_anim, attributFlap), '%s.input1' % md_name)
        cmds.connectAttr('%s.open' % anim, '%s.input2' % md_name)
        cmds.connectAttr('%s.output' % md_name, '%s.%s' % (self.c_loc, attribut))

    def add_wingMatrix(self):
        self.add_attributeMatrix(self.c_loc, self.attr_wingMatrixL)
        self.add_attributeMatrix(self.c_loc, self.attr_wingMatrixR)
        cmds.connectAttr('%s.worldMatrix[0]' % self.wing_L_anim, '%s.%s' % (self.c_loc, self.attr_wingMatrixL))
        cmds.connectAttr('%s.worldMatrix[0]' % self.wing_R_anim, '%s.%s' % (self.c_loc, self.attr_wingMatrixR))

    def print_message(self, addMessage=''):
        cmds.warning('\nCheck nomenclature:')

        message = '\n\nCONTROLLERS:'
        message += '\nc_fly_anim -------      ------ fly_ctrl'
        message += '\nl_elytra_1_anim --      ------ wing_lft_elytra_ctrl'
        message += '\nr_elytra_1_anim --  OR  ------ wing_rgt_elytra_ctrl'
        message += '\nl_wing_1_anim ----      ------ wing_lft_wing_ctrl'
        message += '\nr_wing_1_anim ----      ------ wing_rgt_wing_ctrl'

        if addMessage:
            message += addMessage

        cmds.warning(message)



    def patch_wingsMatrix(self, asset):
        print('\nDelete matrix attributes because those are not baked.')
        print('Replace with locators parentConstrainted to the controllers.')
        do_continue = self.get_controllersForWingMatrix()
        if do_continue:
            self.set_asset(asset)
            if not cmds.objExists('l_wing_worldPos_loc') and not cmds.objExists('r_wing_worldPos_loc'):
                loc_L = cmds.spaceLocator(n='l_wing_worldPos_loc')[0]
                loc_R = cmds.spaceLocator(n='r_wing_worldPos_loc')[0]
                cmds.parent(loc_L, loc_R, self.c_loc)
                cmds.setAttr('%s.v' % (loc_L,), 0)
                cmds.setAttr('%s.v' % (loc_R,), 0)

                cmds.parentConstraint(self.wing_L_anim, loc_L, mo=False)
                cmds.parentConstraint(self.wing_R_anim, loc_R, mo=False)
                return True
            else:
                print('Locators for wings matrix already exists')
                return False

    def patch_1(self, name):
        self.set_asset(name)
        all_ud_attr = cmds.listAttr(self.pos_loc, k=True, ud=True)
        for attr in all_ud_attr:
            self.add_attribute(self.c_loc, attr)
            cmds.connectAttr('%s.%s' % (self.pos_loc, attr), '%s.%s' % (self.c_loc, attr))
            cmds.setAttr('%s.%s' % (self.pos_loc, attr), e=True, k=False,  cb=False)

    def get_asset(self):
        filepath    = cmds.file(q=True, sn=True)
        file_parts  = filepath.split('/')
        scene       = file_parts[-1].split('.')[0]
        scene_parts = scene.split('=')
        asset_parts = scene_parts[-1].split('_')
        asset       = '_'.join(asset_parts[:-1])
        return asset

    def set_asset(self, name):
        self.asset   = name
        self.pos_loc = 'POS_%s_LOC' % self.asset.upper()
        self.c_loc   = 'C_%s_loc' % self.asset

    def do_addAttributes(self):
        if cmds.objExists('%s.%s' % (self.c_loc, self.attr_wingOpenL)) and cmds.objExists('%s.%s' % (self.c_loc, self.attr_wingOpenR)):
            return True
        else:
            return False

    def run(self):
        isElytra, isWings = self.get_controllersElytra(), self.get_controllersWing()
        addMessage = ''

        if not self.c_loc:
            cmds.warning('NO ASSET NAME DEFINED')
            return

        if self.do_addAttributes():
            print('ATTRIBUTES ALREADY EXIST ON %s' % self.c_loc)
            return

        if isElytra:
            print('\n>> ADD ATTRIBUTE FOR ELYTRA')
            self.add_attributOnElytra()
            print('>> ADD ATTRIBUTE FOR ELYTRA   -  DONE')
        else:
            addMessage += '>>>> FOUND NO ELYTRA'

        if isWings:
            print('\n>> ADD ATTRIBUTE FOR WINGS')
            print(self.wing_L_anim)
            print(self.wing_R_anim)
            self.add_attributOnWings()
            print('>> ADD ATTRIBUTE FOR WINGS   -  DONE')
        else:
            addMessage += '\n>>>> FOUND NO WINGS'

        isWingMatrix = self.get_controllersForWingMatrix()
        if isWingMatrix:
            print('\n>> ADD ATTRIBUTE FOR WINGS MATRIX')
            self.add_wingMatrix()
            print('>> ADD ATTRIBUTE FOR WINGS MATRIX   -  DONE')
        else:
            addMessage += '\n>>>> FOUND NO WINGS FOR MATRIX'

        if addMessage:
            self.print_message(addMessage=addMessage)

        if not isElytra and not isWings:
            print('NO ELYTRA OR WINGS FOUND, WITH THE RIGHT NAMES AT LEAST')
