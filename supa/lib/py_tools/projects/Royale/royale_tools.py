# import sys
import logging
import maya.cmds as mc
from maya import mel
import pymel.core as pm
from smks_core.utils.maya import attributes
from smks_core.utils.maya import decorators
from smks_core.utils.maya import display
from smks_core.utils.maya import hierarchy
from smks_core.utils.maya import skin
from smks_core.utils.maya import joints
from smks_core.rigging import safe_duplicate
from smks_core.rigging import skin_tools
from smks_core.rigging import in_mesh_tools
from smks_core.pipe import kabaret_tools as kbt
from smks_core.pipe import lib
from smks_core.pipe import tools as pipe_tools

GLM_SUFFIX = str(lib.GLM_SUFFIX)
GRP_SUFFIX = 'grp'
SPACE = ' ' * 4


def detect_color_change(
        attr_name='placer_Ctrl.color', item='DEFORM', searched_key='color'):
    """Function to be run when team color attribute changes"""
    color = 'red' if mc.getAttr(attr_name) else 'blue'
    display.message('Setting color to {}'.format(color))
    # mc.setAttr(
    #     vrayUserAttr,
    #     'ASSETNAME=King;TYPENAME=CHARS;King=sel;color={}'.format(color),
    #     type='string')
    pipe_tools.update_vray_attr_sub_value(
        item, searched_key=searched_key, new_value=color)


def set_script_job(attr_name='placer_Ctrl.color'):
    """Create a new script job to watch over team color attribute changes"""
    mc.scriptJob(attributeChange=[attr_name, detect_color_change])


def parent_cape_offsets(side='l'):
    l_items = pm.ls('{}_cape*skin'.format(side))
    c_items = pm.ls('c_cape*skin')
    for l_item, c_item in zip(l_items, c_items):
        pm.parent(l_item, c_item)


def get_item_type(item):
    transform_type = item.type()
    shape_type = item.getShape().type() if item.getShape() else None

    if shape_type is None:
        return transform_type
    else:
        if transform_type == 'joint' and shape_type == 'nurbsCurve':
            return 'joint_controller'
        elif transform_type == 'transform' and shape_type == 'nurbsCurve':
            return 'controller'
        else:
            return shape_type


def get_best_parent(item, reference_list, indentation=0):
    """
    :return: item's first maya relative that appears in reference_list
    :rtype: pm.nt.Transform
    """
    logging.info('{}Looking for item {}\'s relatives...'.format(
        SPACE * (1 + indentation), item))
    # relatives = pm.listRelatives(item, allParents=True)
    all_parents = hierarchy.get_all_parents(item)

    logging.debug('reference_list:')
    for ref_item in reference_list:
        logging.debug('{}- {} ({})'.format(
            SPACE * (1 + indentation), ref_item, get_item_type(ref_item)))

    logging.info('all_parents: ')
    for degree, relative in enumerate(all_parents):
        logging.info('{}- [{}] {} ({})'.format(
            SPACE * (2 + indentation), degree, relative,
            get_item_type(relative)))
        if relative.name() == item.name():
            logging.info(
                '{}relative {} is the same as item {} and will be ignored'
                .format(SPACE * (3 + indentation), relative, item))
        else:
            if relative in reference_list:
                logging.info(
                    '{}relative {} is the closest relative ({}) to item {}'
                    .format(SPACE * (3 + indentation), relative, degree, item))
                return relative

    logging.info('{}No relative appear in the reference_list'.format(
        SPACE * (1 + indentation)))
    return None


def get_all_influences(skinned_geometries):
    all_influences = []
    for geometry in skinned_geometries:
        # Get shapes
        # shapes = skin.get_shapes(geometry)

        influences = skin.get_skin_influences(geometry)
        all_influences = set(list(all_influences) + influences)
    logging.debug('Found {} unique influences over {} geometries'.format(
        len(all_influences), len(skinned_geometries)))
    return all_influences


def create_glm_influences(all_influences):
    """
    duplicate influences to create glm_influences
    :return: list of duplicate skin influences (joints)
    :rtype: list
    """
    glm_influences = {}
    for influence in all_influences:
        glm_influence_name = '{}_{}'.format(influence, GLM_SUFFIX)
        if not pm.objExists(glm_influence_name):
            glm_influence = pm.duplicate(
                influence, po=True, n=glm_influence_name)[0]
            attrs = []
            for channel in 'trs':
                for axis in 'xyz':
                    attrs.append('{}.{}{}'.format(
                        glm_influence, channel, axis))
            attributes.lock_attributes(
                attrs, lock=False, keyable=True, channelBox=True)
        else:
            glm_influence = pm.PyNode(glm_influence_name)
        joints.set_draw_style([glm_influence], 0)
        glm_influences[influence] = glm_influence

    return glm_influences


def smart_parent(glm_influences, all_influences):
    """
    parent each glm_influence to its best glm parent
    """
    parented_influences = []
    for influence in all_influences:
        logging.debug('{}- {}'.format(SPACE, influence))

        best_parent = get_best_parent(influence, all_influences)
        logging.debug('{}best_parent: {}'.format(SPACE * 2, best_parent))

        if best_parent is not None:
            glm_influence = glm_influences.get(influence)
            logging.debug('{}glm_influence: {}'.format(
                SPACE * 2, glm_influence))
            glm_parent = glm_influences.get(best_parent)
            logging.debug('{}glm_parent: {}'.format(SPACE * 2, glm_parent))
            if glm_parent is None:
                raise RuntimeError(
                    'best_parent {} does not seem to have a corresponding '
                    'glm_parent')
            pm.parent(glm_influence, glm_parent)
            parented_influences.append(glm_influence)

    logging.info(
        '{}/{} influence joints are parented to another influence joint.'
        .format(len(parented_influences), len(all_influences)))

    return parented_influences


def get_glm_geometry(geometry):
    """
    :return: clean duplicate of given geometry with no ghost shape
    :rtype: pm.nt.Transform
    """
    out_msh = in_mesh_tools.get_out_msh(geometry)
    if out_msh:
        return safe_duplicate.safe_duplicate(out_msh, suffix=GLM_SUFFIX)
    else:
        return None


def transfert_skin(source_geometry, dest_geometry):
    """
    transfert skin weights from soucre_geometry to dest_geometry
    :param source_geometry: maya geometry deformed by a skinCluster
    :param dest _geometry: maya geometry that already has a skinCluster on it
    """
    current_task = kbt.get_current_task()
    skin_export_path = kbt.get_item_skin_export_path_from_task(
        source_geometry, current_task)
    skin_tools.export_skin(source_geometry, skin_export_path)
    remap = '.*;$1_glm'
    skin_tools.import_skin(dest_geometry, skin_export_path, remap=remap)


def normalize_weights(geo, skin_cluster):
    pm.select(geo, replace=True)
    logging.info(
        'normalizing weights on geo: \'{}\' (skinCluster: \'{}\')'.format(
            geo, skin_cluster))
    return pm.skinPercent(skin_cluster, normalize=True)


def smooth_vertex0(geo):
    """
    smooth weights on  given geometry's vertex 0
    """
    mc.select('{}.vtx[0]'.format(geo), replace=True)
    logging.info('current selection: {}'.format(mc.ls(sl=True)))
    mel.eval('doSmoothSkinWeightsArgList 3 { "0", "5", "0", "1"   }')


def create_constraints(glm_influences):
    for src, dest in glm_influences.iteritems():
        pm.parentConstraint(src, dest)
        pm.scaleConstraint(src, dest)


def create_grp(name, parent=None):
    logging.info('name: {}'.format(name))
    group_name = '{}_{}'.format(name, GRP_SUFFIX)
    logging.info('Looking for a group already named {}...{}'.format(
        group_name, pm.objExists(group_name)))
    if not pm.objExists(group_name):
        logging.info('Creating group {}...'.format(group_name))
        return pm.createNode('transform', p=parent, n=group_name)
    else:
        logging.info('Group {} already exists.'.format(group_name))
        return pm.PyNode(group_name)


@decorators.undoable
def create_golaem_rig(skinned_geometries, suffix=GLM_SUFFIX):
    """
    Create a new version of the given skinned geometry with an alternate set of
     influence joints adding a suffix
    """
    if not skinned_geometries:
        raise RuntimeError('Please provide at least one skinned geometry.')
    all_influences = get_all_influences(skinned_geometries)
    glm_influences = create_glm_influences(all_influences)

    # Create new groups
    glm_grp = create_grp(suffix)
    glm_skin_grp = create_grp('{}_skin'.format(suffix), parent=glm_grp)
    glm_geo_grp = create_grp('{}_geo'.format(suffix), parent=glm_grp)

    # Parent Golaem influences to glm_grp
    pm.parent(glm_influences.values(), glm_skin_grp)

    # parented_influences = smart_parent(glm_influences, all_influences)
    glm_geometries = {}
    for geo in skinned_geometries:
        glm_geo = get_glm_geometry(geo)
        if glm_geo:
            pm.parent(glm_geo, glm_geo_grp)

            skin_influences = list(glm_influences.values())
            logging.info('skin_influences: {}'.format(skin_influences))

            skin_cluster = skin.create_skin_cluster(glm_geo, skin_influences)
            logging.info('skin_cluster: {}'.format(skin_cluster))

            transfert_skin(geo, glm_geo)

            normalize_weights(glm_geo, skin_cluster)

            # smooth_vertex0(glm_geo)

            glm_geometries[geo] = glm_geo

    create_constraints(glm_influences)
    reparent(glm_influences.values())
    pm.select(skinned_geometries, replace=True)


@decorators.undoable
def reparent(joints=[]):
    if not joints:
        joints = pm.ls('*_glm', type='joint')
    for jnt in joints:
        logging.info('{}- {}'.format(SPACE, jnt))
        name = jnt.shortName()
        digits = []
        parent_name_characters = []
        for character in name:
            if character.isdigit():
                logging.info('{}Found digit: {}!'.format(
                    SPACE * 2, character))
                digits.append(character)
            else:
                parent_name_characters.append(character)

        logging.info('{}digits: {}'.format(SPACE * 3, digits))
        if digits:
            digit = int(''.join(digits))
            logging.info('{}digit: {}'.format(SPACE * 3, character))

            if digit > 0:
                logging.info('{}looking for parent digit...'.format(
                    SPACE * 4))
                parent_digit = '%02d' % (digit - 1)
                logging.info('{}parent_digit: {}'.format(
                    SPACE * 5, parent_digit))
                parent_name_parts.append(parent_digit)
            else:
                parent_name_parts.append(part)
        else:
            parent_name_parts.append(part)

        if name_parts != parent_name_parts:
            parent_name = '_'.join(parent_name_parts)
            logging.info('{}looking for parent named {}...'.format(
                SPACE * 2, parent_name))
            parents = pm.ls(parent_name, type='joint')
            logging.info('{}parents: \'{}\''.format(SPACE * 2, parents))
            if len(parents) > 1:
                raise RuntimeError(
                    'More than one parent has been found for jnt \'{}\''
                    .format(jnt))
            if parents:
                logging.info('{}Parenting \'{}\' to \'{}\'...'.format(
                    SPACE * 2, jnt, parents[0]))
                pm.parent(jnt, parents[0])


crowd_root_jnt = 'crowd_root_jnt'