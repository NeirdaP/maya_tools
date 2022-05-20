from smks_core.rigging import model_loc
import traceback
import maya.cmds as mc
from smks_core.rigging import create
from .limb import limb_loc as lloc

ROOT_GRP = 'bodyTemplate_root_grp'
SUFFIX_GRP = '_grp'
SUFFIX_GUIDE = '_guide'
SUFFIX_LOC = '_loc'
LOC_GRP = 'loc_grp'
GUIDES_GRP = 'guides_grp'
SYSTEM_GRP = 'system_grp'
global RADIUS
RADIUS = '0.8'


def build_guides(limb_loc):
    limb = limb_loc.replace('_limb_loc', '')

    if mc.objExists(ROOT_GRP):
        print
        'template grp exists'
    else:
        print
        'template grp doesnt exist, creating it'
        mc.group(n=ROOT_GRP, em=True)
        mc.group(n=LOC_GRP, em=True)
        mc.group(n=GUIDES_GRP, em=True)
        mc.group(n=SYSTEM_GRP, em=True)
        frame = mc.curve(n='size_frame', d=1, p=[(-1, 0, 0), (1, 0, 0), (1, 2, 0), (-1, 2, 0), (-1, 0, 0)])
        mc.parent(LOC_GRP, GUIDES_GRP, SYSTEM_GRP, frame, ROOT_GRP)

    segments_names = limb_loc.get_value('segments_names')
    segments = int(limb_loc.get_value('segments'))

    if not segments_names:
        segments_names = []
        for i in range(0, segments):
            segment = limb + '_0{}'.format(str(i))
            segments_names.append(segment)

    first_segment = segments_names[0]
    last_segment = segments_names[-1]

    mid_guides = []

    for i, segment in enumerate(segments_names):
        if segment is first_segment:
            color = 19
        elif segment is last_segment:
            color = 22
        else:
            color = 18

        create_guide(limb_loc, segment, color)

        if i > 0:
            mc.parent(segment + SUFFIX_GUIDE, segments_names[0] + SUFFIX_GUIDE)
            if segment != last_segment:
                guide = segment + SUFFIX_GUIDE
                grp = mc.group(n=guide + SUFFIX_GRP)
                mid_guides.append(grp)

    for i, grp in enumerate(mid_guides):
        mc.pointConstraint(first_segment + SUFFIX_GUIDE, last_segment + SUFFIX_GUIDE, grp, mo=True)

    if segments > 2:
        loc_up = limb + '_up_loc'
        create_obj('loc_up', name=loc_up, color=18)
        if limb == 'arm':
            mc.xform(loc_up, t=(0, 0, -5))
        else:
            mc.xform(loc_up, t=(0, 0, 5))

        for i, mid_guide in enumerate(mid_guides):
            mc.aimConstraint(loc_up, mid_guide)

        # make lines in between guides
        curve = mc.curve(n=limb + '_crv', d=1, p=[(0, 0, 0), (0, 1, 0), (0, 2, 0)])
        curve_bs = mc.curve(n=limb + '_crv_bs', d=1, p=[(0, 0, 0), (0, 1, 0), (0, 2, 0)])
        mc.blendShape(curve_bs, curve, n=limb + '_crv_bsNode', at=True, )
        mc.setAttr('{}_crv_bsNode.{}_crv_bs'.format(limb, limb), 1)

        shapes = mc.listRelatives(curve, allDescendents=True)
        curveShape = shapes[0]
        mc.rename(curveShape, [limb + '_crvShape'])
        bs_shapes = mc.listRelatives(curve_bs, allDescendents=True)
        bs_curveShape = bs_shapes[0]
        mc.rename(bs_curveShape, [limb + '_crv_bsShape'])
        override_color(shape=limb + '_crvShape', color=1)
        override_color(shape=limb + '_crv_bsShape', color=1)

        mc.parent(curve, curve_bs, SYSTEM_GRP)
        mc.parent(loc_up, first_segment + SUFFIX_GUIDE)

        middle_segment = segments_names[int(len(segments_names) / 2)]
        control_segments = first_segment, middle_segment, last_segment
        for axe in 'XYZ':
            for n, segment in enumerate(control_segments):
                mc.connectAttr('{}_locShape.worldPosition[0].worldPosition{}'.format(segment, axe),
                               '{}_crv_bsShape.controlPoints[{}].{}Value'.format(limb, n, axe.lower()))

        # make lines in between middleguide and loc_up
        curve = mc.curve(n=middle_segment + '_poleVector', d=1, p=[(0, 0, 0), (0, 1, 0)])
        shapes = mc.listRelatives(curve, allDescendents=True)
        mc.rename(shapes[0], [middle_segment + '_poleVectorShape'])
        override_color(shape=middle_segment + '_poleVectorShape', color=1)
        mc.parent(curve, SYSTEM_GRP)

        control_locs = middle_segment + SUFFIX_LOC, loc_up
        for axe in 'XYZ':
            for n, segment in enumerate(control_locs):
                mc.connectAttr('{}Shape.worldPosition[0].worldPosition{}'.format(segment, axe),
                               '{}_poleVectorShape.controlPoints[{}].{}Value'.format(middle_segment, n, axe.lower()))


def create_guide(limb_loc, segment, color):
    limb = limb_loc.replace('_model_loc', '')
    limb_type = limb_loc.get_value('limb_type')
    limb_loc_name = limb_loc.name()

    limbs_facial = ['facial_root', 'jaw_root', 'jaw', 'jaw_retain', 'mouth', 'nose', 'nostril', 'cheek', 'corner',
                    'lid_high', 'lid_low', 'brow', 'eye']
    if limb_type in limbs_facial:
        LIMB_GRP = 'facial'
        RADIUS = '0.2'

    limb_body = 'leg', 'arm', 'spine', 'hand', 'foot'
    if limb_type in limb_body:
        LIMB_GRP = 'body'
        RADIUS = '1'

    else:
        LIMB_GRP = 'None'
        RADIUS = '0.8'

    guide = segment + SUFFIX_GUIDE
    create_obj('sphere', name=guide, radius=RADIUS)
    lloc.add_and_link_limb_loc_attribute(guide, limb_loc_name, 'guides')
    shape = mc.listRelatives(guide, children=True)
    override_color(shape=shape[0], color=color)
    loc = segment + SUFFIX_LOC
    create_obj('loc', name=loc)
    lloc.add_and_link_limb_loc_attribute(loc, limb_loc_name, 'guides_additional_nodes')
    axes_loc = segment + '_axes'
    create_obj('axes_loc', name=axes_loc)
    lloc.add_and_link_limb_loc_attribute(loc, limb_loc_name, 'guides_additional_nodes')

    mc.parent(loc, LOC_GRP)
    mc.parent(axes_loc + '_anim', loc)
    mc.parent(guide, GUIDES_GRP)
    mc.parentConstraint(guide, loc)


def create_obj(obj, name, radius=1, color=23):
    if obj == 'sphere':
        mc.sphere(n=name, radius=radius)

    if obj == 'loc':
        mc.spaceLocator(n=name)

    if obj == 'axes_loc':
        create.controller(core_name=name, shape_preset='axes_ctr')

    if obj == 'loc_up':
        loc_up = mc.spaceLocator(n=name)
        shape = mc.listRelatives(loc_up, children=True)
        override_color(shape=shape[0], color=color)


def override_color(shape, color):
    mc.setAttr(shape + '.overrideEnabled', 1)
    mc.setAttr(shape + '.overrideColor', color)

def delete_guides (limb_loc) :


    all = ''