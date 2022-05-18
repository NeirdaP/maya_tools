from smks_core.logging import LOGGER
from smks_core.utils.maya import pymel_tools
from maya_tools.supa.lib.py_tools.features.neo_pymonk.character.limbs import limb


SUFFIX_GUIDE = '_guide'

def get_children(item):
    """
    :return: list of item's children transforms
    :rtype: list
    """
    py_item = pymel_tools.get_pymel_item(item)
    return py_item.listRelatives(type='transform')


def create_guides(limb_loc):
    """
    Create one or more guides from limb_loc stored data
    :param limb_loc:
    :type limb_loc: model.character.limbs.LimbLoc
    """
    name = limb_loc.name()
    LOGGER.info('name: {}'.format(name))

    limb_type = limb_loc.get_value('limb_type')
    LOGGER.info('limb_type: {}'.format(limb_type))


    pos = limb.graph_position (limb_loc)
    segments = limb_loc.get_value('segments')
    LOGGER.info('segments: {}'.format(segments))
    segments_names = limb_loc.get_value('segments_names')

    if segments != nombre_names :
        raise ValueError('Segment names and number of segments do not match')

    if type == 'other' :
        for i in range (0,segments) :
            segments_names.append (name + '_' + str(i))

    for i in range (0,segments) :

        shape (shape_preset = axes_ctr)
        mc.xform (translation = pos)


    update_LimbLoc = limb_loc.set_value('guides', segments_names)
    #add_and_link_limb_loc_attr (Alise)

def build_limb(limb_loc):
    """
    Create joints and controllers from limb_loc stored data
    :param limb_loc:
    :type limb_loc: model.character.limbs.LimbLoc
    """
    name = limb_loc.name()
    LOGGER.info('name: {}'.format(name))

    limb_type = limb_loc.get_value('limb_type')
    LOGGER.info('limb_type: {}'.format(limb_type))

    guides = limb_loc.get_value('guides')
    LOGGER.info('segments: {}'.format(guides))

    pos = mc.xform
    pos = get_2d_pos ()

    build_fk = limb_loc.get_value('build_fk')
    LOGGER.info('build_fk: {}'.format(build_fk))

    build_ik = limb_loc.get_value('build_ik')
    LOGGER.info('build_ik: {}'.format(build_ik))

    create_joints(limb_loc)

    create_controllers(limb_loc, positions_list, colors_list)

    raise NotImplementedError('Not implemented yet.')


def unbuild_limb(limb_loc):
    """
    Delete joints and controllers associated to limb_loc
    :param limb_loc:
    :type limb_loc: model.character.limbs.LimbLoc
    """

    joints = limb_loc.get_value('joints')
    LOGGER.info('joints: {}'.format(joints))

    controllers = limb_loc.get_value('controllers')
    LOGGER.info('controllers: {}'.format(controllers))

    system_nodes = limb_loc.get_value('system_nodes')
    LOGGER.info('system_nodes: {}'.format(system_nodes))

    raise NotImplementedError('Not implemented yet.')

def create_joints (limb_loc) :
    guides = my_new_model_loc.get_value('guides')
    created_joints = []

    for i, guide in enumerate (guides) :
        pos = mc.xform (guide + '_guide', query = True, t = True, r = True, ws = True)
        jnt = mc.joint (n= guide + '_jnt', p= pos)
        created_joints.append (guide)

        limb_loc.set_value('joints', created_joints)
        # add_and_link_limb_loc_attr (Alise)

def create_controllers () :
    guides = my_new_model_loc.get_value('guides')
    created_ctr = []

    for i, guide in enumerate (guides) :
        pos = mc.xform (guide + '_guide', query = True, t = True, r = True, ws = True)
        ctr = mc.circle (n= guide + '_ctr', p= pos)
        created_ctr.append (guide)

        limb_loc.set_value('controllers', created_ctr)
        # add_and_link_limb_loc_attr (Alise)

        for i in mc.ls('*.Limb_Type', o=True):
            if mc.getAttr('%s.Limb_Type' % i) == limbType:
                guide = i
                guides.append(guide)