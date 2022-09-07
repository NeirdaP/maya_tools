#import maya.cmds as cmds

class AnimForLoc(object):

    def __init__(self):
        super(AnimForLoc, self).__init__()
        import maya.cmds
        self.maya = maya

    def create_animForLoc(self, locator, size=1):
        '''
        The "locator" param must be the name of the locator to setup.
        It must contain the objects whose bounding box will be
        use to place the animation controlers (in its center)

        The locator must follow the naming convention:
            <side>_<object_name>_loc

        '''
        maya = self.maya

        # Put everything in a "ShotSetup" sub-namespace

        namespace, locator_short_name = locator.rsplit('|', 1)[-1].rsplit(':',1)
        namespace += ':ShotSetup'

        # Base name for new nodes:

        try:
            if not locator_short_name.endswith('_loc'):
                raise ValueError()
            name = locator_short_name.rsplit('_',1)[0]
            side, basename = name.split('_', 1)
        except ValueError:
            raise ValueError('Locator %r is not like <side>_<object_name>_loc :/'%(locator_short_name,))

        # Names for the node we'll create

        name_anim1 = namespace+':'+basename+'_anim'
        name_anim2 = namespace+':'+basename+'_secondary_anim'
        group_name = namespace+':'+basename+'_anim_grp'
        parent_constraint_name = namespace+':'+locator_short_name+'_parentConstraint'
        scale_constraint_name = namespace+':'+locator_short_name+'_scaleConstraint'

        # Dont do it twice !

        if maya.cmds.objExists(name_anim1):
            print((
                '#--- The controler for %s:%s already exists, Centered Anim '
                'Controler creation aborted.' % (
                    namespace.split(':')[-2], locator_short_name,
                )
            ))
            return
        print('#--- Creating Centered Anim Controlers for', locator_short_name)

        # Find anim loc location

        bbox = maya.cmds.exactWorldBoundingBox(locator)
        x = (bbox[0] + bbox[3]) / 2
        y = (bbox[1] + bbox[4]) / 2
        z = (bbox[2] + bbox[5]) / 2
        transR = maya.cmds.xform(
            locator, query=True, worldSpace=True, rotation=True)

        # Ensure namespace exists

        if not maya.cmds.namespace(exists=namespace):
            maya.cmds.namespace(addNamespace=namespace)

        # Create controlers

        maya.cmds.select(clear=True)
        se = 1 * size
        anim1 = self._create_anim(name_anim1, se+2)
        anim2 = self._create_anim(name_anim2, se)
        maya.cmds.parent(anim2, anim1)
        maya.cmds.select(anim1, replace=True)

        # Create group and constraints, parent everything to the group

        group  = maya.cmds.group(name=group_name)
        maya.cmds.xform(group, worldSpace=True, translation=(x,y,z))
        maya.cmds.xform(group, worldSpace=True, rotation=(transR[0],transR[1],transR[2]))

        print(('>>>>>>>', anim2, locator, parent_constraint_name))
        pc = maya.cmds.parentConstraint(anim2, locator, name=parent_constraint_name, maintainOffset=True)
        maya.cmds.parent(pc, group)
        sc = maya.cmds.scaleConstraint(anim2, locator, name=scale_constraint_name, maintainOffset=True)
        maya.cmds.parent(sc, group)
        maya.cmds.select(anim1, r=True)

    def _create_anim(self, name, se):
        maya = self.maya
        anim = maya.cmds.curve(n=name, d=1, p=([se,0,se], [-se,0,se], [-se,0,-se,], [se,0,-se], [se,0,se]))
        maya.cmds.delete(anim, constructionHistory=True)
        shape = maya.cmds.listRelatives(anim, shapes=True)[0]
        n_shp = anim + 'Shape'
        maya.cmds.rename(shape, n_shp)
        maya.cmds.setAttr(n_shp + '.overrideEnabled', 1)
        maya.cmds.setAttr(n_shp + '.overrideColor', 14)
        return anim

    # Selection
    def create_animLocForSel(self, size=1):
        sel = self.maya.cmds.ls(sl=True)
        for obj in sel:
            self.create_animForLoc(obj, size)

    ### GALION SALLE DES MOTEURS
    def create_animLocFor_galionSalleDesMoteurs(self):
        self.create_animLocFor_pileA()
        #dont do those, they dont need it and I cant restore their anim anyway :/ self.create_animLocFor_fusibles_bol()
        self.create_animLocFor_fusibles_autres()
        self.create_animLocFor_allumettes()

    # Pile A
    def create_animLocFor_pileA(self):
        pile_locs = self.maya.cmds.ls(
            'CONCAT:galion_salle_des_moteurs:id*:ForAnim:pile_a*:C_pile_a_loc',
            type='transform')
        for pile_loc in pile_locs:
            self.create_animForLoc(pile_loc, size=5)

    # Fusibles
    def create_animLocFor_allFusibles(self):
        self.create_animLocFor_fusibles_bol()
        self.create_animLocFor_fusibles_autres()

    def create_animLocFor_fusibles_bol(self):
        locs = self.maya.cmds.ls(
            'CONCAT:galion_salle_des_moteurs:id*:ForAnim:bol_a_fusibles*:C_fusible*_loc',
            type='transform')
        for loc in locs:
            self.create_animForLoc(loc, size=2)

    def create_animLocFor_fusibles_autres(self):
        locs = self.maya.cmds.ls(
            'CONCAT:galion_salle_des_moteurs:id*:ForAnim:fusibles*:C_fusibles_loc',
            type='transform')
        for loc in locs:
            self.create_animForLoc(loc, size=2)
        locs = self.maya.cmds.ls(
            'CONCAT:galion_salle_des_moteurs:id*:ForAnim:fusible_deteriore*:C_fusible_deteriore_loc',
            type='transform')
        for loc in locs:
            self.create_animForLoc(loc, size=2)

    # Allumettes
    def create_animLocFor_allumettes(self):
        locs = self.maya.cmds.ls(
            'CONCAT:galion_salle_des_moteurs:id*:ForAnim:allumettes*:C_allumettes_loc',
            type='transform')
        for loc in locs:
            self.create_animForLoc(loc, size=2)
