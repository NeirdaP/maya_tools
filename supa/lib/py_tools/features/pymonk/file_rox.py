

import maya.cmds as mc
import limb
from smks.core import shape
from smks_core.rigging import shapes
from smks_core.rigging import update_item_shape


SUFFIX_GUIDE = '_guide'
SUFFIX_CTR = '_ctr'
SUFFIX_LOC +


def create_guide(self, limb):
    """Create limb guide."""
    pos = limb.get_2d_position()
    self._guide = self.builder.create_item(item_type = 'guide', offset = pos)
    self._guide = self.builder.create_items(item_type='controllers', offset = pos)
    add_limb_attr (limb)
    locator_guide(name = limb + suffix_guide, pos = pos)
    mc.parent(loc, guide)

def build_or_refresh (limb) :
    limb_loc = limb + SUFFIX_LOC
    state = my_new_model_loc.get_value('guides')
    if not guides:
        create_guide(limb)
    if guides :
        refresh(limb)

def refresh (limb) :

    # unbuild
    # sortir les children dans un groupe
    guide = limb + suffix_guide
    ctr = limb + suffix_ctr
    children = mc.listRelatives(guide, children=True)
    children_grp = mc.group(n=limb + '_children_grp', em=1)
    mc.parent(children[0], children_grp)

    # remember infos
    old_guide = mc.duplicate(guide, n=guide + '_tmp')
    old_ctr = mc.duplicate(ctr, n=ctr + '_tmp')
    shape = mc.listRelatives(ctr, allDescendents=True)
    color = mc.getAttr(shape [0]+ '.overrideColor')

    # delete old guide
    remove_guides_from_LimbLoc (limb)
    mc.delete(guide, ctr)

    # rebuild_limb
    new_guide = create_guide(limb)
    ctr_guide(limb)
    mc.xform (old_guide, new_guide)
    mc.xform (old_ctr, new_ctr)
    children = mc.listRelatives(limb + '_children_grp', children=True)
    mc.parent(children[0], guide)

    shape_ref_item = old_ctr
    items = [new_ctr,]
    update_item_shape.update_items_shape(items, shape_ref_item)

    #delete tmp objects
    mc.delete('*children_grp', '*_tmp')

def add_guide_to_LimbLoc (limb) :
    loc = limb + '_model_loc'
    guides = loc.get_value('guides')
    add_guide = loc.set_value('guides', guides + [limb])

def remove_guides_from_LimbLoc (limb) :
    loc = limb + '_model_loc'
    loc.set_value('guides', [])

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




def ctr_guide (limb,pos) :

    #make curves
    ctr = mc.circle(n = limb + suffix_ctr)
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


def locator_guide (limb,pos) :

    # make axes
    x = 'x'
    mc.spaceLocator(n=x)
    mc.setAttr(x + '.localScaleY', 0)
    mc.setAttr(x + '.localScaleZ', 0)
    mc.setAttr(x + 'Shape' + '.overrideEnabled', 1)
    mc.setAttr(x + 'Shape' + '.overrideColor', 13)
    y = 'y'
    mc.spaceLocator(n=y)
    mc.setAttr(y + '.localScaleX', 0)
    mc.setAttr(y + '.localScaleZ', 0)
    mc.setAttr(y + 'Shape' + '.overrideEnabled', 1)
    mc.setAttr(y + 'Shape' + '.overrideColor', 14)
    z = 'z'
    mc.spaceLocator(n=z)
    mc.setAttr(z + '.localScaleX', 0)
    mc.setAttr(z + '.localScaleY', 0)
    shape = mc.listRelatives(z, children=True)
    mc.setAttr(shape[-1] + '.overrideEnabled', 1)
    mc.setAttr(shape[-1] + '.overrideColor', 6)

    # merge
    mc.select('y', 'z')
    sel = mc.ls(sl=True)
    shapes = mc.listRelatives(c=True)
    mc.parent(shapes, x, r=True, s=True)
    mc.rename(x, limb + 'axes')
    loc = limb + 'axes'
    mc.delete(sel)

    #move
    mc.xform (loc, pos)

def delete_guide(limb):
    if limb is 'arm':
        limbType = 0

    if limb is 'leg':
        limbType = 1

    guides = []

    for i in mc.ls('*.Limb_Type', o=True):
        if mc.getAttr('%s.Limb_Type' % i) == limbType:
            guide = i
            guides.append(guide)

    print
    guides
    mc.delete(guides)
