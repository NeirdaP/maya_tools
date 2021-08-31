# import sys
import logging
import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import display
from smks_core.utils.maya import decorators
from smks_core.utils.maya import skin
from smks_core.utils.maya import hierarchy
from smks_core.rigging import skin_tools
from smks_core.rigging import safe_duplicate
from smks_core.pipe import tools as pipe_tools
from smks_core.pipe import lib
from smks_core.pipe import kabaret_tools as kbt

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
    # Create new group
    glm_grp = pm.createNode('transform', n='{}_{}'.format(
        GLM_SUFFIX, GRP_SUFFIX))
    glm_skin_grp = pm.createNode('transform', p=glm_grp, n='{}_skin_{}'.format(
        GLM_SUFFIX, GRP_SUFFIX))

    glm_influences = {}
    for influence in all_influences:
        glm_influence = pm.duplicate(
            influence, po=True, n='{}_{}'.format(influence, GLM_SUFFIX))[0]
        pm.parent(glm_influence, glm_skin_grp)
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
    return safe_duplicate.safe_duplicate(geometry, suffix=GLM_SUFFIX)


def transfert_skin(source_geometry, dest_geometry):
    current_task = kbt.get_current_task()
    skin_export_path = kbt.get_item_skin_export_path_from_task(
        source_geometry, current_task)
    skin_tools.export_skin(source_geometry, skin_export_path)
    remap = '.*;$1_glm'
    skin_tools.import_skin(dest_geometry, skin_export_path, remap=remap)


@decorators.undoable
def create_golaem_rig(skinned_geometries):
    all_influences = get_all_influences(skinned_geometries)
    glm_influences = create_glm_influences(all_influences)
    # parented_influences = smart_parent(glm_influences, all_influences)
    glm_geometries = {}
    for geo in skinned_geometries:
        glm_geo = get_glm_geometry(geo)
        skin_influences = list(glm_influences.values())
        logging.info('skin_influences: {}'.format(skin_influences))
        skin_cluster = skin.create_skin_cluster(glm_geo, skin_influences)
        logging.info('skin_cluster: {}'.format(skin_cluster))
        transfert_skin(geo, glm_geo)
        glm_geometries[geo] = glm_geo
