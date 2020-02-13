import copy
import pprint
import logging
from . import exceptions, limb_builder, parentable_limb

print '(module) {}'.format(__name__)

SPACE = ' ' * 4


class Limb(parentable_limb.ParentableLimb):
    """Class that defines the most basic limb."""

    #          ___
    # | |\ | |  |
    # | | \| |  |
    #
    def __init__(self, parent):
        super(Limb, self).__init__(parent=parent)
        self._builder = None

        self._guides = []
        self._base_joints = []
        self._skin_joints = []
        self._controllers = []
        self._limbs_2d_positions = {}
        self._limbs_3d_positions = {}

    @property
    def builder(self):
        if self._builder is None:
            self._builder = limb_builder.LimbBuilder(self)
        return self._builder

    @property
    def guides(self):
        return self.builder.guides

    @property
    def base_joints(self):
        return self.builder.base_joints

    @property
    def skin_joints(self):
        return self.builder.skin_joints

    @property
    def controllers(self):
        return self.builder.controllers

    @property
    def limbs_2d_positions(self):
        # _2d_positions = copy.deepcopy(self.root._limbs_2d_positions)
        _2d_positions = self.root._limbs_2d_positions
        logging.info('2d_positions:')
        pprint.pprint(_2d_positions)
        return self.root._limbs_2d_positions

    @property
    def limbs_3d_positions(self):
        _3d_positions = copy.deepcopy(self.root._limbs_3d_positions)
        logging.info('3d_positions:')
        pprint.pprint(_3d_positions)
        return _3d_positions

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    def set_limbs_2d_positions(self, limbs_2d_positions_dict):
        logging.info('limbs_2d_positions_dict:')
        pprint.pprint(limbs_2d_positions_dict)
        self.root._limbs_2d_positions = limbs_2d_positions_dict
        logging.info('self.root._limbs_2d_positions:')
        pprint.pprint(self.root._limbs_2d_positions)

    def set_limbs_3d_positions(self, limbs_3d_positions_dict):
        self.root._limbs_3d_positions = limbs_3d_positions_dict

    def get_2d_position(self):
        logging.info('Getting {} 2d coordinates...'.format(self.name))
        _2d_position = self.limbs_2d_positions.get(self.name, [])
        logging.info('_2d_position: {}'.format(_2d_position))
        return _2d_position

    def get_3d_position(self):
        _2d_position = self.get_2d_position()
        if not _2d_position:
            logging.warning('limb instance: {}'.format(self))
            raise exceptions.LimbInstanceError(
                "Limb '{}' has no 2d coordinates.".format(self.name))
        # Add a 0 value on the Z axis
        _2d_position.append(0)
        _3d_position = self.limbs_3d_positions.get(self, _2d_position)
        logging.info('_3d_position: {}'.format(_3d_position))
        return _3d_position

    def get_matrix(self):
        x_pos, y_pos, z_pos = self.get_3d_position()
        return [
            1.0, 0.0, 0.0, 0.0,
            0.0, 1.0, 0.0, 0.0,
            0.0, 0.0, 1.0, 0.0,
            x_pos, y_pos, z_pos, 1.0
        ]

    def create_guides(self):
        """Create limb guides."""
        self._guides = self.builder.create_items('guide')
        for child in self.children:
            child.create_guides()

    def create_base_joints(self):
        """Create limb base_joints."""
        self._base_joints = self.builder.create_items('base_joint')
        for child in self.children:
            child.create_base_joints()

    def create_controllers(self):
        self._controllers = self.builder.create_items('controller')
        for child in self.children:
            child.create_controllers()

    def create_skin_joints(self):
        """Create limb skin_joints."""
        self._skin_joints = self.builder.create_items('skin_joint')
        for child in self.children:
            child.create_skin_joints()
