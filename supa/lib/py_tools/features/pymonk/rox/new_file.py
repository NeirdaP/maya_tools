

import maya.cmds as mc
import limb
from smks.core import shape


def create_guides(self):
    """Create limb guides."""
    self._guides = self.builder.create_items('guide')
    for child in self.children:
        child.create_guides()
        pos = limb.get_2d_position()
        create_items(item_type='controllers', offset = pos )
        locator_guide(name = name, pos = pos)
        crr_guide (name = name, pos = pos)
        mc.parent(loc, guide)

class refresh (name) :

    def unbuild_limb (name) :
        #sortir les children dans un groupe
        children = mc.listRelatives(guide_to_unbuild, children=True)
        children_grp = mc.grp (n = name + '_children_grp', em = 1 )
        mc.parent (children [0], children_grp)

        #remember le ctr
        old_ctr = (mc.ls (name + '_guide_ctr'))
        mc.rename (old ctr, guide + 'old_ctr')
        old_ctr_grp = mc.group (name + 'old_ctr_grp')
        mc.parent (old_ctr, grp)

        #delete le guide
        mc.delete (name + '_guide')

    def rebuild_limb (name) :
        guide = create_guides(name = name)
        children = mc.listRelatives(children_grp, children=True)
        mc.parent (children_grp [0], guide)
        copy_shape (old_ctr, new_ctr)
        mc.delete (old_ctr_grp)

def limbs_eyes () :
    sides = 'l', 'r'
    for i in sides :
        eye = side + '_cornea_msh'
        axes = 'x', 'y', 'z'
        posX = mc.objectCenter(eye, x=True, gl=True)
        posY = mc.objectCenter(eye, y=True, gl=True)
        posZ = mc.objectCenter(eye, z=True, gl=True)

        loc = mc.spaceLocator(absolute=True, name='l_eye_loc')
        mc.xform(loc, ws=True, translation=[posX, posY, posZ])
        eye_pos = mc.xform(loc, ws=True, query=True, translation=True)

        create_guides(offset = eye_pos)


def ctr_guide (name,pos) :

    #make curves
    ctr = mc.circle(n = name)
    mc.xform (ctr, pos)
    shape = mc.listRelatives(ctr, children=True)

    left_ctr = mc.ls ('l_*')
    right_ctr = mc.ls ('r_*')
    center_ctr = mc.ls ('c_*')

    for i, curve in enumerate (left_ctr) :
    mc.select (curve)
    shape = mc.listRelatives(curve, children=True)
    mc.setAttr(shape[-1] + '.overrideEnabled', 1)
    mc.setAttr(shape[-1] + '.overrideColor', 6)

    for i, curve in enumerate (right_ctr) :
    mc.select (curve)
    shape = mc.listRelatives(curve, children=True)
    mc.setAttr(shape[-1] + '.overrideEnabled', 1)
    mc.setAttr(shape[-1] + '.overrideColor', 6)

    for i, curve in enumerate (center_ctr) :
    mc.select (curve)
    shape = mc.listRelatives(curve, children=True)
    mc.setAttr(shape[-1] + '.overrideEnabled', 1)
    mc.setAttr(shape[-1] + '.overrideColor', 17)


    #merge
    mc.select('x', 'y', 'z')
    sel = mc.ls(sl=True)
    shapes = mc.listRelatives(c=True)
    mc.parent(shapes, loc, r=True, s=True)
    mc.delete(sel)

    #move
    mc.xform (loc, pos)


def locator_guide (name,pos) :

    #make curves
    x = mc.curve(n='x', d=1, p=[(-2, 0, 0), (2, 0, 0)])
    shape = mc.listRelatives(x, children=True)
    mc.setAttr(shape[-1] + '.overrideEnabled', 1)
    mc.setAttr(shape[-1] + '.overrideColor', 13)
    y = mc.curve(n='y', d=1, p=[(0, -2, 0), (0, 2, 0)])
    shape = mc.listRelatives(y, children=True)
    mc.setAttr(shape[-1] + '.overrideEnabled', 1)
    mc.setAttr(shape[-1] + '.overrideColor', 14)
    z = mc.curve(n='z', d=1, p=[(0, 0, -2), (0, 0, 2)])
    shape = mc.listRelatives(z, children=True)
    mc.setAttr(shape[-1] + '.overrideEnabled', 1)
    mc.setAttr(shape[-1] + '.overrideColor', 6)
    loc = mc.spaceLocator(n= name + '_axes')


    #merge
    mc.select('x', 'y', 'z')
    sel = mc.ls(sl=True)
    shapes = mc.listRelatives(c=True)
    mc.parent(shapes, loc, r=True, s=True)
    mc.delete(sel)

    #move
    mc.xform (loc, pos)
