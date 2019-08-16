import os
import logging
import maya.cmds as mc

from supa.tools.lib.py_tools.maya import attributes

SPACE = ' ' * 4


def switch_asset(declination, generic='FrozenSisters'):
    diffuse_path = os.path.join(
        'P:',
        os.path.sep,
        'kabaret_projects',
        'disneybounce',
        'WORK',
        'banks',
        'Bank',
        'CHARS',
        declination,
        'shad_render',
        'maps',
        '{}_1001_Diffuse.png'.format(declination.lower()))

    atlas_path = os.path.join(
        'P:',
        os.path.sep,
        'kabaret_projects',
        'disneybounce',
        'WORK',
        'banks',
        'Bank',
        'CHARS',
        declination,
        'shad_render',
        'maps',
        'atlas',
        'atlas.png')

    mc.setAttr('face_anim_root.asset_name', declination, type="string")
    mc.setAttr('anna_1001_diffuse.fileTextureName', diffuse_path, type="string")
    mc.setAttr('atlas.fileTextureName', atlas_path, type="string")

def patch_twist():
    get_rotate_nodes = mc.ls('*_get_rotate')
    for get_rotate_node in get_rotate_nodes:
        logging.info('get_rotate_node: {}'.format(get_rotate_node))
        anim = '{}_anim'.format(get_rotate_node.split('_')[0])
        if not mc.objExists(anim):
            logging.warning('{}anim {} does not exist'.format(SPACE, anim))
        logging.info('{}anim: {}'.format(SPACE, anim))
        logging.info('{}Connecting {} -> {}...'.format(SPACE * 2, anim, get_rotate_node))

        twist_attr = attributes.add_attr(anim, 'double', 'twist')
        mc.connectAttr(twist_attr, '{}.rotate_z'.format(get_rotate_node))
