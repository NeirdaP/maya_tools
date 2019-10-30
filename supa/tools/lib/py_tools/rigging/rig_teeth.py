import logging
import maya.cmds as mc
from . import deformers, rig_tools
from ..maya import bounding_boxes
# reload(deformers)
# reload(rig_tools)
# reload(bounding_boxes)

SPACE = ' ' * 4

def run(meshes, ref_transform=None):
    logging.info('meshes: {}'.format(meshes))

    dimensions = bounding_boxes.get_dimensions(meshes)
    logging.info('dimensions: {}'.format(dimensions))
    logging.info('dimensions.x: {}'.format(dimensions[0]))
    logging.info('dimensions.y: {}'.format(dimensions[1]))
    logging.info('dimensions.z: {}'.format(dimensions[2]))

    bbox = bounding_boxes.get_items_bounding_box(meshes)
    logging.info('bbox[1]: {}'.format(bbox[1]))

    position_dict = {
        'high': 'High',
        'upper': 'High',
        'up': 'High',
        'low': 'Low',
        'lower': 'Low',
        'down': 'Low'
    }
    orient = {
        'v': [0, 0, 90],
        'h': [0, 90, 90],
    }
    sign_dict = {
        'High': 1,
        'Low': -1
    }
    position = ''
    for mesh in meshes:
        for particle in position_dict.keys():
            for part in (particle, particle.capitalize()):
                if part in mesh:
                    logging.info(
                        '{}position is now: {}'.format(SPACE, position))
                    position = position_dict.get(particle)
    logging.info('position: {}'.format(position))

    base_name = 'c_teeth{}'.format(position)
    controller, node = mc.circle(
        nr=(0, 1, 0),
        radius=max(dimensions[:2]) * .6,
        centerZ=dimensions[2] * -.8,
        sections=32,
        n='_'.join([base_name, 'anim']))
    joint = mc.joint(n='_'.join([base_name, 'skin']))

    anim_null, controller = rig_tools.add_null(controller)
    logging.info('controller: {}'.format(controller))
    logging.info('anim_null: {}'.format(anim_null))

    for direction in 'vh':
        logging.info('base_name: {}'.format(base_name))
        logging.info('position: {}'.format(position))
        logging.info('direction: {}'.format(direction))

        offset = dimensions[1] * sign_dict.get(position) * .5
        logging.info('offset: {}'.format(offset))

        if position == 'High':
            height = bbox[1]
        elif position == 'Low':
            height = bbox[4]
        logging.info('height: {}'.format(height))

        bend_name = '_'.join([base_name, position, direction])
        bend = deformers.add_nonLinear(
            meshes,
            deformer_type='bend',
            name=bend_name,
            controller=controller,
            remove_list=[])
        logging.info('{}_bend: {}'.format(direction, bend))
        world_position = mc.xform(bend, q=True, ws=True, t=True)
        world_position = (world_position[0], height, bbox[5])
        mc.xform(bend, ws=True, t=world_position)
        mc.xform(anim_null, ws=True, t=world_position)

        front_cv = '{}Shape.cv[17]'.format(controller)
        logging.info('front_cv: {}'.format(front_cv))

        world_cv_position = mc.xform(front_cv, q=True, ws=True, t=True)
        logging.info('world_cv_position: {}'.format(world_cv_position))
        new_world_cv_position = (
            world_cv_position[0],
            world_cv_position[1] + offset,
            world_cv_position[2])
        logging.info('new_world_cv_position: {}'.format(new_world_cv_position))
        mc.xform(front_cv, ws=True, t=new_world_cv_position)

        mc.setAttr('.'.join([bend, 'r']), *orient.get(direction))
        mc.parent(bend, controller)
