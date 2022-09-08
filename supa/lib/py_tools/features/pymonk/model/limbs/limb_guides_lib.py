from smks_core.rigging import update_item_shape
import maya.cmds as mc
from smks_core.rigging import model_loc
import traceback

ROOT_GRP = 'bodyTemplate_root_grp'
SUFFIX_GRP = '_grp'
SUFFIX_GUIDE = '_guide'
LOC_GRP = 'loc_grp'
GUIDES_GRP = 'guide_grp'
SYSTEM_GRP = 'system_grp'


def limb_lib(limb_loc):
    limb = limb_loc.replace('_model_loc', '')

    if mc.objExists(ROOT_GRP):
        print()
        'template grp exists'
    else:
        print()
        'template grp doesnt exist, creating it'
        mc.group(n=ROOT_GRP, em=True)
        mc.group(n=LOC_GRP, em=True)
        mc.group(n=GUIDES_GRP, em=True)
        mc.group(n=SYSTEM_GRP, em=True)
        frame = mc.curve(n='size_frame', d=1, p=[(-1, 0, 0), (1, 0, 0), (1, 2, 0), (-1, 2, 0), (-1, 0, 0)])
        mc.parent(LOC_GRP, GUIDES_GRP, SYSTEM_GRP, frame, ROOT_GRP)

    segments_names = limb_loc.get_value('segments_names')
    print()
    segments_names
    first_segment = segments_names[0]
    last_segment = segments_names[-1]
    mid_guides = []

    for i, segment in enumerate(segments_names):
        create_guide(segment)
        if i > 0:
            mc.parent(segment + SUFFIX_GUIDE, segments_names[0] + SUFFIX_GUIDE)
            if segment != last_segment:
                guide = segment + SUFFIX_GUIDE
                grp = mc.group(n=guide + SUFFIX_GRP)
                mid_guides.append(grp)

    for i, grp in enumerate(mid_guides):
        mc.pointConstraint(first_segment + SUFFIX_GUIDE, last_segment + SUFFIX_GUIDE, grp, mo=True)

    loc_up = mc.spaceLocator(n=limb + '_up_loc')
    curve = mc.curve(n=limb + '_crv', d=1, p=[(0, 0, 0), (0, 1, 0), (0, 2, 0)])
    curve_bs = mc.curve(n=limb + '_crv_bs', d=1, p=[(0, 0, 0), (0, 1, 0), (0, 2, 0)])
    mc.blendShape(curve_bs, curve, n=limb + '_crv_bsNode', at=True, )
    mc.setAttr('{}_crv_bsNode.{}_crv_bs'.format(limb, limb),1)

    shapes = mc.listRelatives(curve, allDescendents=True)
    curveShape = shapes[0]
    mc.rename(curveShape, [limb + '_crvShape'])
    bs_shapes = mc.listRelatives(curve_bs, allDescendents=True)
    bs_curveShape = bs_shapes[0]
    mc.rename(bs_curveShape, [limb + '_crv_bsShape'])

    mc.parent(curve, curve_bs, loc_up, SYSTEM_GRP)

    for axe in 'XYZ':
        for n, segment in enumerate(segments_names):
            mc.connectAttr('{}_locShape.worldPosition[0].worldPosition{}'.format(segment, axe),
                           '{}_crv_bsShape.controlPoints[{}].{}Value'.format(limb, n, axe.lower()))


def create_guide(segment):
    guide = mc.sphere(n=segment + SUFFIX_GUIDE)
    loc = mc.spaceLocator(n=segment + '_loc')

    mc.parent(loc, LOC_GRP)
    mc.parent(guide, GUIDES_GRP)
    mc.parentConstraint(guide, loc)


