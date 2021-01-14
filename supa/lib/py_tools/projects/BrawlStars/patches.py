import pymel.core as pm
import maya.cmds as mc
import logging
from smks_core.utils.maya import bounding_boxes, constraint, decorators
from smks_core.utils.maya import deformers as maya_deformers
from smks_core.rigging import deformers as rig_deformers, rig_tools
from smks_core.rigging import mass_compensation, name, rivet


SPACE = ' ' * 4

DEFAULT_NAMING_CONVENTION = name.DEFAULT_NAMING_CONVENTION


def insert_child_null(item, name):
    """
    Create and return a scale_null which is child or given face_anim_root_name
    """
    # head_controller = 'head'
    item_homonyms = mc.ls(item)
    if not item_homonyms:
        logging.error('No item named {} could be found.'.format(item))
    elif len(item_homonyms) > 1:
        logging.error('More than 1 item named {} has been found'.format(item))
    else:
        item = item_homonyms[0]
        children = mc.listRelatives(item, c=True)
        child_null = mc.createNode('transform', n=name)

        mc.parent(child_null, item, r=True)
        mc.parent(children, child_null)
    return child_null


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


def create_squash_controller(height):
    squash_anim = rig_tools.create_controller(
        'Sphere',
        name='new_controller',
        suffix='anim',
        direction=(0, 1, 0),
        scale=(height * .5, ) * 3,
        naming_convention=None)
    for shape in squash_anim.getShapes():
        pm.select('{}.cv[*]'.format(shape), r=True)
        pm.move((0, height * .5, 0), r=True, os=True, wd=True)
        pm.select(clear=True)
    logging.info('squash_anim: {}'.format(squash_anim))
    return squash_anim


def create_body_squash(geometries):
    """
    Create a body squash non linear deformer on given geoetries, place it at
    the center of the grid and return its handle
    """
    width, height, depth = bounding_boxes.get_dimensions(geometries)
    squash_anim = create_squash_controller(height)

    body_squash_handle = rig_deformers.add_nonLinear(
        geometries, 'squash', name='body_squash', controller=squash_anim,
        custom_name='', remove_list=[])
    pm.xform(body_squash_handle, ws=True, t=[0, 0, 0])
    pm.parent(body_squash_handle, squash_anim)
    logging.info('body_squash_handle: {}'.format(body_squash_handle))

    body_squash = maya_deformers.get_deformer_from_handle(body_squash_handle)
    logging.info('body_squash: {}'.format(body_squash))
    squash_anim.lowBound.set(0)
    squash_anim.highBound.set(2)

    return squash_anim


def create_facial_squash(
        edges, squash_null, squash_system_grp, test_sphere=False,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    """Create a facial squash system base on distance between rivets"""
    curves = []
    logging.info('Creating curves from edges...')
    base_name = 'head_squash'
    for i, edge in enumerate(edges):
        curve, curve_node = pm.polyToCurve(
            edge, form=2, degree=1, conformToSmoothMeshPreview=1,
            n=naming_convention.get_name(
                '{}_{}'.format(base_name, i + 1), 'nurbsCurve'))
        curves.append(curve)
    logging.info('{}curves: {}'.format(SPACE, curves))

    loft, loft_node = pm.loft(curves, n=naming_convention.get_name(
        base_name, 'loft'))
    logging.info('{}loft: {}'.format(SPACE, loft))
    logging.info('{}loft_node: {}'.format(SPACE, loft_node))

    loft_shape = loft.getShapes()[0]
    logging.info('{}loft_shape: {}'.format(SPACE, loft_shape))

    cfsi = pm.createNode('curveFromSurfaceIso', n='{}_cfsi'.format(base_name))
    cfsi.isoparmValue.set(0.5)
    pm.connectAttr(loft_shape.worldSpace[0], cfsi.inputSurface)

    curve_info = pm.createNode('curveInfo', n='{}_ci'.format(base_name))
    pm.connectAttr(cfsi.outputCurve, curve_info.inputCurve)

    # rest_value = curve_info.arcLength.get()
    stretch_ratio_attr = mass_compensation.get_stretch_ratio_attr(
        input_attr=curve_info.arcLength,
        base_name=base_name,
        global_scale_attr=pm.Attribute('superROOT.globalScale'))

    mass_comp_attr = mass_compensation.add_mass_compensation(
        stretch_ratio_attr=stretch_ratio_attr,
        base_name=base_name)
    logging.info('{}mass_comp_attr: {}'.format(SPACE, mass_comp_attr))

    pm.parent(curves, loft, squash_system_grp)
    if test_sphere:
        sphere, sphere_node = pm.sphere(n=naming_convention.get_name(
            '{}_test_sphere'.format(base_name), 'nurbsSurface'))
        pm.connectAttr(stretch_ratio_attr, sphere.scaleX)
        pm.connectAttr(mass_comp_attr, sphere.scaleY)
        pm.connectAttr(stretch_ratio_attr, sphere.scaleZ)

        pm.xform(
            sphere, ws=True,
            t=[
                pm.xform(edges[0], q=True, ws=True, t=True)[1],
                pm.xform(edges[0], q=True, ws=True, t=True)[1],
                0])
        pm.parent(sphere, squash_system_grp)
        logging.info('{}sphere: {}'.format(SPACE, sphere))

    pm.connectAttr(stretch_ratio_attr, squash_null.scaleX)
    pm.connectAttr(mass_comp_attr, squash_null.scaleY)
    pm.connectAttr(stretch_ratio_attr, squash_null.scaleZ)


@decorators.undoable
def squash_patch(
        geometries, edges, face_root='face_anim_root', anim_root='ROOT',
        naming_convention=DEFAULT_NAMING_CONVENTION):
    logging.info('Applying Squash patch...')
    squash_system_grp = pm.createNode(
        'transform', n=naming_convention.get_name('squash_system', 'group'))

    squash_anim = create_body_squash(geometries)
    face_squash_null = insert_child_null(face_root, 'face_squash_null')
    face_squash_null = pm.PyNode(face_squash_null)
    create_facial_squash(
        edges, face_squash_null, squash_system_grp, test_sphere=True,
        naming_convention=naming_convention)

    head_rivet = rivet.create_rivet(edges, name='head')
    constraint.remove_constraints(face_root)
    pm.parentConstraint(head_rivet, face_root, mo=True)

    pm.parent(squash_anim, anim_root)
