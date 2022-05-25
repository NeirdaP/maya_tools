from supa.lib.py_tools.features.neo_pymonk.model.character.limbs.limb import limb_loc as lloc
import traceback
import maya.cmds as mc
from smks_core.rigging import create
from supa.lib.py_tools.features.neo_pymonk.model.character.limbs.limb import limb_loc as lloc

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
        create_obj('size_frame', name='size')
        shape = mc.listRelatives('size_frame', allDescendents=True)
        override_color(shape[0], color=14)
        create_obj('sphere', name='root_guide')
        shape = mc.listRelatives('root_guide', children=True)
        override_color(shape=shape[0], color=14)

        mc.parent(LOC_GRP, GUIDES_GRP, SYSTEM_GRP, 'size_frame', ROOT_GRP)
        mc.parent('root_guide', GUIDES_GRP)

    segments_names = limb_loc.get_value('segments_names')
    segments = int(limb_loc.get_value('segments'))

    if not segments_names:
        segments_names = []
        for i in range(0, segments):
            segment = limb + '_0{}'.format(str(i))
            segments_names.append(segment)

    if len(segments_names) != segments:
        raise ValueError('Segments names and number of segments do not match')

    first_segment = segments_names[0]
    last_segment = segments_names[-1]

    mid_guides = []

    # sets colors for the guides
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
                guide_grp = mc.group(n=guide + SUFFIX_GRP)
                mid_guides.append(guide)

    # put a constrain aim so that every guide points to its child
    for i, segment in enumerate(segments_names):
        if segment != segments_names[-1]:
            mc.aimConstraint(segments_names[i + 1] + '_loc', segment + SUFFIX_LOC)

    # set the different constrain values for the segments
    number_of_mid = float(len(mid_guides)+1)
    percentage = (1/number_of_mid)

    for i, grp in enumerate(segments_names):
        if grp != last_segment and grp != first_segment:
            value1 = i*percentage
            value2  = 1-value1
            mc.pointConstraint(first_segment + SUFFIX_GUIDE, last_segment + SUFFIX_GUIDE, grp + '_guide_grp', mo=True)
            mc.setAttr('{}_pointConstraint1.{}W0'.format(grp + SUFFIX_GUIDE + SUFFIX_GRP, first_segment + SUFFIX_GUIDE),
                       value2)
            mc.setAttr('{}_pointConstraint1.{}W1'.format(grp + SUFFIX_GUIDE + SUFFIX_GRP, last_segment + SUFFIX_GUIDE),
                       value1)

    if segments > 2:
        loc_up = limb + '_up_loc'
        create_obj('loc_up', name=loc_up, color=18)
        if limb == 'arm':
            mc.xform(loc_up, t=(0, 0, -5))
        else:
            mc.xform(loc_up, t=(0, 0, 5))

        mid_guide = mid_guides[int(len(mid_guides) / 2)]
        mc.aimConstraint (loc_up, mid_guide + SUFFIX_GRP)
        for i, grp in enumerate (mid_guides) :
            print grp
            mc.aimConstrain (loc_up, grp)

        #make list of as many vertexes as there is guides
        vertexes= []
        for i in range (segments) :
            vertex = (0,0,0)
            vertexes.append(vertex)

        # make lines in between guides
        curve = mc.curve(n=limb + '_crv', d=1, p=vertexes)
        curve_bs = mc.curve(n=limb + '_crv_bs', d=1, p=vertexes)
        mc.blendShape(curve_bs, curve, n=limb + '_crv_bsNode', at=True, )
        mc.setAttr('{}_crv_bsNode.{}_crv_bs'.format(limb, limb), 1)
        # lloc.add_and_link_limb_loc_attribute(curve, limb_loc_name, 'guides_additional_nodes')
        # lloc.add_and_link_limb_loc_attribute(curve_bs, limb_loc_name, 'guides_additional_nodes')

        shapes = mc.listRelatives(curve, allDescendents=True)
        curveShape = shapes[0]
        mc.setAttr('{}.overrideDisplayType'.format(curveShape), 2)
        mc.rename(curveShape, [limb + '_crvShape'])
        bs_shapes = mc.listRelatives(curve_bs, allDescendents=True)
        bs_curveShape = bs_shapes[0]
        mc.setAttr('{}.overrideDisplayType'.format(bs_curveShape), 2)
        mc.rename(bs_curveShape, [limb + '_crv_bsShape'])
        override_color(shape=limb + '_crvShape', color=1)
        override_color(shape=limb + '_crv_bsShape', color=1)

        mc.parent(curve, curve_bs, SYSTEM_GRP)
        mc.parent(loc_up, first_segment + SUFFIX_GUIDE)

        # connect lines to locs
        control_guides =  segments_names

        for axe in 'XYZ':
            for n, guide in enumerate(control_guides):
                mc.connectAttr('{}_loc_xShape.worldPosition[0].worldPosition{}'.format(guide, axe),
                               '{}_crv_bsShape.controlPoints[{}].{}Value'.format(limb, n, axe.lower()))

        # make lines in between middle guide and loc_up
        curve = mc.curve(n=mid_guide + '_poleVector', d=1, p=[(0, 0, 0), (0, 1, 0)])
        # lloc.add_and_link_limb_loc_attribute(curve, limb_loc_name, 'guides_additional_nodes')
        shapes = mc.listRelatives(curve, allDescendents=True)
        mc.setAttr('{}.overrideDisplayType'.format(shapes[0]), 2)
        mc.rename(shapes[0], [mid_guide + '_poleVectorShape'])
        override_color(shape=mid_guide + '_poleVectorShape', color=1)
        mc.parent(curve, SYSTEM_GRP)

        control_loc = mid_guide.replace('_guide', '_loc_x'), limb + '_up_loc'
        for axe in 'XYZ':
            for n, loc in enumerate(control_loc):
                mc.connectAttr('{}Shape.worldPosition[0].worldPosition{}'.format(loc, axe),
                               '{}_poleVectorShape.controlPoints[{}].{}Value'.format(mid_guide, n, axe.lower()))


def create_guide(limb_loc, segment, color):
    limb = limb_loc.replace('_model_loc', '')
    type = limb_loc.get_value('type')
    limb_loc_name = limb_loc.name()

    limbs_facial = ['facial_root', 'jaw_root', 'jaw', 'jaw_retain', 'mouth', 'nose', 'nostril', 'cheek', 'corner',
                    'lid_high', 'lid_low', 'brow', 'eye']
    if type in limbs_facial:
        LIMB_GRP = 'facial'
        RADIUS = 0.2

    limb_body = 'leg', 'arm', 'spine', 'hand', 'foot'
    if type in limb_body:
        LIMB_GRP = 'body'
        RADIUS = 1

    else:
        LIMB_GRP = 'None'
        RADIUS = 0.8

    guide = segment + SUFFIX_GUIDE
    create_obj('sphere', name=guide, radius=RADIUS)
    # lloc.add_and_link_limb_loc_attribute(guide, limb_loc_name, 'guides')
    loc = segment + SUFFIX_LOC
    create_obj('loc', name=segment)
    shape = mc.listRelatives(guide, children=True)
    override_color(shape=shape[0], color=color)
    # lloc.add_and_link_limb_loc_attribute(loc, limb_loc_name, 'guides_additional_nodes')
    # parent = lloc.get_limb_loc_parent (limb_loc_name)
    # mc.parent (guide, parent)

    mc.parent(loc, guide)
    mc.parent(guide, GUIDES_GRP)


def create_obj(obj, name, radius=1, color=23):
    if obj == 'sphere':
        mc.sphere(n=name, radius=radius)

    if obj == 'loc':
        create.axes_locator(core_name=name)
        mc.scale(2, 2, 2)

    if obj == 'loc_up':
        loc_up = mc.spaceLocator(n=name)
        shape = mc.listRelatives(loc_up, children=True)
        override_color(shape=shape[0], color=color)

    if obj == 'size_frame':
        create.frame(core_name=name)
        mc.scale(18, 18, 18, obj)
        mc.xform(obj, t=(-9, 9, 0))
        mc.move(0, 0, 0, obj + '.scalePivot', obj + '.rotatePivot')
        mc.makeIdentity(obj, apply=True, translate=True, scale=True)


def override_color(shape, color):
    mc.setAttr(shape + '.overrideEnabled', 1)
    mc.setAttr(shape + '.overrideColor', color)


def delete_guides(limb_loc):
    all = limb_loc.get_all_connections
    mc.delete(all)


limb_loc = spine_limb_loc
build_guides(limb_loc)



