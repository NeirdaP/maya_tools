import pymel.core as pm
import maya.cmds as mc
import logging
from smks_core.utils.maya import bounding_boxes, deformers as maya_deformers
from smks_core.rigging import deformers as rig_deformers, rig_tools


def resize_character():
    # Resize Character to scale 10
    super_root_name = 'superROOT'
    logging.info('Looking for {}...'.format(super_root_name))
    if not mc.objExists(super_root_name):
        logging.error('no {} item could be found'.format(super_root_name))
    else:
        logging.info('Resizing character to scale 10...')
        super_root = super_root_name
        mc.setAttr('{}.globalScale'.format(super_root), 10)


def lamp_patch():
    super_root = pm.PyNode('superROOT')
    anim_nulls = pm.ls('face_center_loc', 'face_up_loc', '*anim_null*')
    for anim_null in anim_nulls:
        curve_null = None
        for child in pm.listRelatives(anim_null, type='transform', c=True):
            if 'curve_null' in str(child):
                curve_null = child
        # if curve_null is None:
        #     logging.warning('No curve_null could be found for {}.'.format(
        #         anim_null))
        for channel in 'trs':
            md = pm.createNode('multiplyDivide', n='{}_{}_md'.format(
                anim_null, channel))
            if channel == 's':
                md.input1.set(1, 1, 1)
            else:
                md.input1.set(
                    pm.xform(anim_null, q=True, r=True, **{
                        't': channel == 't',
                        'ro': channel == 'r',
                        's': channel == 's'}))
            for axis in 'XYZ':
                pm.connectAttr(
                    super_root.globalScale, '{}.input2{}'.format(md, axis))
            if channel == 's' and curve_null:
                pm.connectAttr(md.output, '{}.{}'.format(curve_null, channel))
            else:
                pm.connectAttr(md.output, '{}.{}'.format(anim_null, channel))


def create_body_squash(geometries):
    """
    Create a body squash non linear deformer on given geoetries, place it at
    the center of the grid and return its handle
    """
    width, height, depth = bounding_boxes.get_dimensions(geometries)
    squash_anim = rig_tools.create_controller(
        'Sphere',
        name='new_controller',
        suffix='anim',
        direction=(0, 1, 0),
        scale=(height * .5, ) * 3,
        naming_convention=None)
    pm.select('{}.cv[*]'.format(squash_anim), r=True)
    pm.move(r=True, os=True, wd=(0, height * .5, 0))
    pm.select(clear=True)
    logging.info('squash_anim: {}'.format(squash_anim))

    body_squash_handle = rig_deformers.add_nonLinear(
        geometries, 'squash', name='body_squash', controller=None,
        custom_name='', remove_list=[])
    pm.xform(body_squash_handle, ws=True, t=[0, 0, 0])
    logging.info('body_squash_handle: {}'.format(body_squash_handle))

    body_squash = maya_deformers.get_deformer_from_handle(body_squash_handle)
    logging.info('body_squash: {}'.format(body_squash))
    body_squash.lowBound.set(0)
    body_squash.highBound.set(2)


def squash_patch(geometries):
    logging.info('Applying Squash patch...')
    create_body_squash(geometries)
