import logging
import maya.cmds as mc
from . import deformers, rig_tools
from ..maya import bounding_boxes

SPACE = ' ' * 4


class RigBend(object):

    def __init__(
            self, geometries, ref_transform, base_name='bendable',
            remote=False):
        super(RigBend, self).__init__()
        self.geometries = geometries
        self.ref_transform = ref_transform
        self.base_name = base_name

        self.dimensions = bounding_boxes.get_dimensions(self.geometries)
        self.bbox = bounding_boxes.get_items_bounding_box(self.geometries)
        logging.info('self.bbox[1]: {}'.format(self.bbox[1]))

        logging.info('self.geometries: {}'.format(self.geometries))
        logging.info('self.dimensions: {}'.format(self.dimensions))
        logging.info('self.dimensions.x: {}'.format(self.dimensions[0]))
        logging.info('self.dimensions.y: {}'.format(self.dimensions[1]))
        logging.info('self.dimensions.z: {}'.format(self.dimensions[2]))

        self.run()
        if remote:
            logging.info('remote: {}'.format(remote))
            self.remote()

    def run(self):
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
        for mesh in self.geometries:
            for particle in position_dict.keys():
                for part in (particle, particle.capitalize()):
                    if part in mesh:
                        logging.info(
                            '{}position is now: {}'.format(SPACE, position))
                        position = position_dict.get(particle)
        logging.info('position: {}'.format(position))

        base_name = '{}{}'.format(self.base_name, position)
        controller, node = mc.circle(
            nr=(0, 1, 0),
            radius=max(self.dimensions[:2]) * .6,
            centerZ=self.dimensions[2] * -.8,
            sections=32,
            n='_'.join([base_name, 'anim']))
        joint = mc.joint(n='_'.join([self.base_name, 'skin']))

        anim_null, controller = rig_tools.add_null(controller)
        logging.info('controller: {}'.format(controller))
        logging.info('anim_null: {}'.format(anim_null))

        for direction in 'vh':
            logging.info('base_name: {}'.format(base_name))
            logging.info('position: {}'.format(position))
            logging.info('direction: {}'.format(direction))

            offset = self.dimensions[1] * sign_dict.get(position) * .5
            logging.info('offset: {}'.format(offset))

            if position == 'High':
                height = self.bbox[1]
            elif position == 'Low':
                height = self.bbox[4]
            logging.info('height: {}'.format(height))

            bend_name = '_'.join([base_name, direction])
            bend = deformers.add_nonLinear(
                self.geometries,
                deformer_type='bend',
                name=bend_name,
                controller=controller,
                remove_list=[])
            logging.info('bend: {}'.format(bend))
            world_position = mc.xform(bend, q=True, ws=True, t=True)
            world_position = (world_position[0], height, self.bbox[5])
            if self.ref_transform:
                world_position = mc.xform(
                    self.ref_transform, q=True, ws=True, t=True)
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
            logging.info('new_world_cv_position: {}'.format(
                new_world_cv_position))
            mc.xform(front_cv, ws=True, t=new_world_cv_position)

            mc.setAttr('.'.join([bend, 'r']), *orient.get(direction))
            mc.parent(bend, controller)

    def remote(self):
        self.remote_controller = mc.circle(
            n='{}_remote_anim'.format(self.base_name))
