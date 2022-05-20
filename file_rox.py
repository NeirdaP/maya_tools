

import maya.cmds as mc
import limb
from smks.core import shape
from smks_core.rigging import shapes


SUFFIX_GUIDE = '_guide'
SUFFIX_CTR = '_ctr'


def create_guide(self, limb):
    """Create limb guide."""
    pos = limb.get_2d_position()
    self._guide = self.builder.create_item('guide', offset = pos)
    create_items(item_type='controllers', offset = pos)
    add_limb_attr (limb)
    locator_guide(name = limb + suffix_guide, pos = pos)
    mc.parent(loc, guide)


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
    mc.delete(guide, ctr)

    # rebuild_limb
    guide = create_guides(limb)
    ctr_guide(limb)
    children = mc.listRelatives(limb + '_children_grp', children=True)
    mc.parent(children[0], guide)

    #copy attr shapes and color
    new_ctr = limb + suffix_ctr
    new_shape = mc.listRelatives(new_ctr, allDescendents=True)
    mc.setAttr(new_shape[0] + '.overrideEnabled', 1)
    mc.setAttr(new_shape[0] + '.overrideColor', color)

    #delete tmp objects
    mc.delete('*children_grp', '*_tmp')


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


def add_limb_attr (limb) :

    mc.addAttr (sn = 'Limb_Type', attributeType = 'enum', enumName =
        'arm:clavicle:eye:eyes:foot:hand:head:jaw:leg:root:shoulders:spine:teethHigh:teethLow:toe:other',
        dv = limbType, hidden = True )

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


def get_limb_info(limb):

    if limb is 'arm':
        limbType = 0
        locs = mc.ls('shoulder_loc', 'elbow_loc', 'wrist_loc')
        crv = mc.ls ('arm_crv')

    if limb is 'clavicle':
        limbType = 1

    if limb is 'eye':
        limbType = 2

    if limb is 'eyes':
        limbType = 3

    if limb is 'foot':
        limbType = 4

    if limb is 'hand':
        limbType = 5

    if limb is 'head':
        limbType = 6

    if limb is 'jaw':
        limbType = 7

    if limb is 'leg':
        limbType = 8
        locs = mc.ls('knee_loc', 'ankle_loc', 'hip_loc')
        crv = mc.ls ('leg_crv')

    if limb is 'root':
        limbType = 9

    if limb is 'shoulders':
        limbType = 10

    if limb is 'spine':
        limbType = 11

    if limb is 'teethHigh':
        limbType = 12

    if limb is 'teethLow':
        limbType = 13

    if limb is 'toe':
        limbType = 14

    if limb is 'other':
        limbType = 15

def test_guides () :
    my_new_model_loc.set_value('guides', [])

    my_new_model_loc.set_value('guides', ['eye', 'nose', 'mouth'])

    guides = my_new_model_loc.get_value('guides')
    if not guides:
        print
        'is empty'

    if guides:
        print
        'is not empty'

    loc = my_new_model_loc
    guides = loc.get_value('guides')
    print
    guides
    add_guide = loc.set_value('guides', guides + ['jaw'])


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