import logging
import maya.cmds as mc
from smks_core.utils.maya import bounding_boxes
from smks_core.rigging import create, rig_tools

SPACE = ' ' * 4


def add_cores(items):
    mc.select(cl=True)
    duplicate_items = []
    locators = []
    for item in items:
        name_parts = item.split('_')

        core_name_parts = list(name_parts)
        core_name_parts.insert(1, 'core')

        locator_name_parts = list(name_parts)
        locator_name_parts[1] = 'loc'

        locator = mc.spaceLocator(n='_'.join(locator_name_parts))[0]
        locators.append(locator)
        matrix = mc.xform(item, q=True, ws=True, matrix=True)

        logging.info('Applying {} matrix to {}...'.format(item, locator))
        mc.select(cl=True)
        mc.xform(locator, ws=True, matrix=matrix)
        duplicate_item = mc.duplicate(item, rr=True, name='_'.join(
            core_name_parts))[0]
        logging.info('{}- {}'.format(SPACE, duplicate_item))
        duplicate_items.append(duplicate_item)
    logging.info('items ({})'.format(len(items)))
    logging.info('duplicate_item ({})'.format(len(duplicate_item)))
    logging.info('locators ({})'.format(len(locators)))

    logging.info('Parenting items...')
    for item, duplicate_item, locator in zip(items, duplicate_items, locators):
        logging.info('{}- item: {}'.format(SPACE, item))
        logging.info('{}- duplicate_item: {}'.format(SPACE, duplicate_item))
        logging.info('{}- locator: {}'.format(SPACE, locator))
        logging.info('')

        for i, obj in enumerate([item, duplicate_item]):
            mc.parent(obj, locator, a=True)
            for channel in 'trs':
                for axis in 'xyz':
                    value = 0
                    if channel == 's':
                        value = 1
                        if i:
                            value = .5
                    mc.setAttr('{}.{}{}'.format(obj, channel, axis), value)


def add_emitters(vertices, base_name='blob'):
    if not vertices:
        raise RuntimeError('Please provide vertices')

    for i, vertex in enumerate(vertices):
        mc.select(vertex, r=True)
        mc.emitter(vertex, type='surface', name='_'.join(
            [base_name, str(i), 'emitter']))


def rig_blobs(items):
    transform_type = 'transform'
    anims = []
    for item in items:
        mc.select(cl=True)

        position = mc.xform(item, q=True, ws=True, t=True)
        matrix = mc.xform(item, q=True, ws=True, matrix=True)
        dimensions = bounding_boxes.get_dimensions([item, ])
        logging.info('dimensions: {}'.format(dimensions))
        scale = [_ * .5 for _ in dimensions]

        anim = create.create_preset_curve(
            shape_preset='Sphere',
            transform_type=transform_type,
            scale=scale,
            name='_'.join([item, 'anim']))
        anim_null, anim = rig_tools.add_null(anim)
        mc.xform(anim_null, ws=True, t=position)

        sub_anim = create.create_preset_curve(
            shape_preset='Sphere',
            transform_type=transform_type,
            name='_'.join([item, 'sub', 'anim']))
        mc.xform(sub_anim, ws=True, matrix=matrix)

        mc.parent(sub_anim, anim)

        mc.parentConstraint(sub_anim, item)
        mc.scaleConstraint(sub_anim, item)

        for ctrl, attr in ((anim, 'controls'), (sub_anim, 'subControls')):
            mc.connectAttr(
                '.'.join(['c_center_anim', attr]), '.'.join([ctrl, 'v']))

        anims.append(anim)


def unaprent_and_constraint():
    """unparent and constraintParent instead."""
    anim_nulls = mc.ls('blob*_loc_anim_null')
    for anim_null in anim_nulls:
        parent = mc.listRelatives(anim_null, parent=True)[0]
        mc.parent(anim_null, world=True)
        mc.parentConstraint(parent, anim_null)


def connect_sub_anim_scales():
    sub_anims = mc.ls('blob*_loc_sub_anim')
    locs = mc.ls('mod:blob*_loc')
    for sub_anim, loc in zip(sub_anims, locs):
        for axis in 'xyz':
            attr = 's{}'.format(axis)
            mc.connectAttr('.'.join([sub_anim, attr]), '.'.join([loc, attr]))


def connect_loc_anim_scales():
    anim_nulls = mc.ls('blob*_loc_anim_null')
    for anim_null in anim_nulls:
        for axis in 'xyz':
            attr = 's{}'.format(axis)
            mc.connectAttr(
                '.'.join(['global_scale_null', attr]),
                '.'.join([anim_null, attr]))


def add_grp_on_locs():
    """Add world oriented groups as parent and at locators' position."""
    locators = mc.ls('blob*_loc')
    for locator in locators:
        position = mc.xform(locator, q=True, ws=True, t=True)
        grp = mc.createNode('transform', n='{}_grp'.format(locator))
        mc.xform(grp, ws=True, t=position)
        mc.parent(grp, 'blob_msh_grp')
        mc.parent(locator, grp)


def rig_loc_grps():
    """
    Rig loc_grps from mod, by constraining them and connecting their scale
    from anim controllers.
    """
    loc_grps = mc.ls('mod:blob*_loc_grp')
    anims = mc.ls('blob*_loc_anim')
    for loc_grp, anim in zip(loc_grps, anims):
        mc.parentConstraint(anim, loc_grp)
        for axis in 'xyz':
            attr = 's{}'.format(axis)
            mc.connectAttr('.'.join([anim, attr]), '.'.join([loc_grp, attr]))
