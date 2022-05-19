from smks_core.rigging import update_item_shape
import maya.cmds as mc
from smks_core.rigging import model_loc
import traceback
from smks_core.rigging import update_item_shape
import maya.cmds as mc
from smks_core.rigging import model_loc
import traceback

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
    limb = limb_loc.replace('_model_loc', '')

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
        if segment is first_segment :
            color = 19
        elif segment is last_segment :
            color = 22
        else :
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
        loc_up = mc.spaceLocator(n=limb + '_up_loc')
        mc.xform (loc_up, t = (0,-5,5))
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
        for i, mid_guide in enumerate (mid_guides):
            mc.aimConstraint(loc_up, mid_guide)

        mc.parent(curve, curve_bs, SYSTEM_GRP)
        mc.parent (loc_up, first_segment + SUFFIX_GUIDE)

        middle_segment = segments_names[int(len(segments_names) / 2)]
        control_segments = first_segment,middle_segment, last_segment
        for axe in 'XYZ':
            for n, segment in enumerate(control_segments):
                mc.connectAttr('{}_locShape.worldPosition[0].worldPosition{}'.format(segment, axe),
                               '{}_crv_bsShape.controlPoints[{}].{}Value'.format(limb, n, axe.lower()))

def create_guide(limb_loc, segment, color):
    limb = limb_loc.replace('_model_loc', '')
    limb_type = limb_loc.get_value('limb_type')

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

    guide = mc.sphere(n=segment + SUFFIX_GUIDE, radius=RADIUS)
    shape = mc.listRelatives(guide, children=True)
    mc.setAttr(shape[0] + '.overrideEnabled', 1)
    mc.setAttr(shape[0] + '.overrideColor', color)
    loc = mc.spaceLocator(n=segment + SUFFIX_LOC)

    mc.parent(loc, LOC_GRP)
    mc.parent(guide, GUIDES_GRP)
    mc.parentConstraint(guide, loc)


