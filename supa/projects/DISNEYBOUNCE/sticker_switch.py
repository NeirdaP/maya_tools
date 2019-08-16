import os
import maya.cmds as mc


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
    get_rotate_nodes = maya.cmds.ls('*_get_rotate')
    get_rotate_node in get_rotate_nodes:
        anim = '{}_anim'.format(get_rotate_node.split('_')[0])
        mc.connectAttr(
            '{}.twist'.format(anim), '{}.rotate_z'.format(get_rotate_node))
