import logging
import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import display
from smks_core.utils.maya import skin
from smks_core.pipe import tools as pipe_tools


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


def get_best_parent(item, reference_list, indentation=0):
    """
    :return: item's first maya relative that appears in reference_list
    :rtype: pm.nt.Transform
    """
    logging.info('{}Looking for item {}\'s relatives...'.format(
        SPACE * (1 + indentation), item))
    relatives = pm.listRelatives(item, allParents=True)
    for degree, relative in enumerate(relatives):
        logging.info('{}- [{}] {}'.format(
            SPACE * (2 + indentation), degree, relative))
        if relative in reference_list:
            logging.info(
                '{}relative {} is the closest relative ({}) to item'.format(
                    SPACE * (3 + indentation), relative, degree))
            return relative

    logging.info('{}No relative appear in the reference_list'.format(
        SPACE * (1 + indentation)))
    return None


def create_golaem_rig(skinned_geometries):
    all_influences = []
    for geometry in skinned_geometries:
        # Get shapes
        # shapes = skin.get_shapes(geometry)

        influences = skin.get_skin_influences(geometry)
        all_influences = set(list(all_influences) + influences)
    logging.info('Found {} unique influences over {} geometries'.format(
        len(all_influences), len(skinned_geometries)))

    # Create new group
    glm_grp = pm.createNode('transform', n='{}_grp')
    glm_skin_grp = pm.createNode('transform', p=glm_grp, n='{}_skin_grp')

    # duplicate influences to create glm_influences
    glm_influences = {}
    for influence in all_influences:
        glm_influence = pm.duplicate(influence, po=True)
        pm.parent(glm_influence, glm_skin_grp)
        glm_influences[influence] = glm_influence

    # parent each glm_influence to its best glm parent
    for influence in influences:
        logging.info('{}- {}'.format(SPACE, influence))

        best_parent = get_best_parent(influence, all_influences)
        logging.info('{}best_parent: {}'.format(SPACE * 2, best_parent))

        glm_influence = glm_influences.get(influence)
        logging.info('{}glm_influence: {}'.format(SPACE * 2, glm_influence))
        glm_parent = glm_influences.get(best_parent)
        logging.info('{}glm_parent: {}'.format(SPACE * 2, glm_parent))
        pm.parent(glm_influence, glm_parent)
