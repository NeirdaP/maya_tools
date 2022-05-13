import copy
from smks_core.logging import LOGGER
from pprint import pformat
from smks_core.utils.python import math_tools

from maya_tools.supa.lib.py_tools.features.pymonk.model.limbs import limb_builder, parentable_limb
from maya_tools.supa.lib.py_tools.features.pymonk.model import exceptions


class Limb(parentable_limb.ParentableLimb):
    """Class that defines the most basic limb."""

    @staticmethod
    def revert_2d_position(_2d_position):
        if not _2d_position:
            raise ValueError(
                'Expected a 2d position of type (x, y), got {}'.format(
                    _2d_position))
        if len(_2d_position) != 2:
            raise IndexError(
                'Input should be a [x, y] list. (Given: {})'.format(
                    _2d_position))
        x, y = _2d_position
        revert_2d_position = [x, -y]
        LOGGER.debug('revert_2d_position: {}'.format(revert_2d_position))
        return revert_2d_position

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
        self._limbs_2d_size = {}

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
        LOGGER.info('2d_positions:')
        LOGGER.info(pformat(_2d_positions))
        return copy.deepcopy(_2d_positions)

    @property
    def limbs_2d_size(self):
        _2d_size = self.root._limbs_2d_size
        LOGGER.debug('_2d_size:')
        LOGGER.debug(pformat(_2d_size))
        return copy.deepcopy(self.root._limbs_2d_size)

    @staticmethod
    def get_y_min(input_dict):
        """
        Return minnimum Y value from input_dict
        """
        if not input_dict:
            raise ValueError('input_dict cannot be empty')
        LOGGER.info('input_dict:')
        LOGGER.info(pformat(input_dict))
        y_dict = {}
        for key, value in input_dict.iteritems():
            x, y = value
            y_dict[y] = key

        LOGGER.info('sorted(y_dict.items()):')
        LOGGER.info(pformat(sorted(y_dict.items())))
        min_val, min_limb = min(sorted(y_dict.items()))
        LOGGER.debug('min_val: {}'.format(min_val))
        return min_val

    @property
    def normalized_2d_positions(self):
        """
        Revert and Normalize between 0 to 1 meter the entire values base on
        max Y value.
        """
        LOGGER.info('self.limbs_2d_positions:')
        LOGGER.info(pformat(self.limbs_2d_positions))
        min_val = self.get_y_min(self.limbs_2d_positions)
        normalized_2d_positions = {}
        for key, values in self.limbs_2d_positions.iteritems():
            new_values = []
            for value in values:
                new_values.append(
                    math_tools.normalize(
                        value,
                        old_range=(0, abs(min_val)),
                        new_range=(0, 100)))
            normalized_2d_positions[key] = new_values

        LOGGER.info('normalized_2d_positions:')
        LOGGER.info(pformat(normalized_2d_positions))
        if not normalized_2d_positions:
            raise ValueError('Unable to get normalized_2d_positions')
        return normalized_2d_positions

    @property
    def limbs_3d_positions(self):
        _3d_positions = copy.deepcopy(self.root._limbs_3d_positions)
        LOGGER.info('3d_positions:')
        LOGGER.info(pformat(_3d_positions))
        return _3d_positions

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    def set_limbs_2d_positions(self, limbs_2d_positions_dict):
        LOGGER.debug('limbs_2d_positions_dict:')
        LOGGER.debug(pformat(limbs_2d_positions_dict))
        self.root._limbs_2d_positions = limbs_2d_positions_dict
        LOGGER.debug('self.root._limbs_2d_positions:')
        LOGGER.debug(pformat(self.root._limbs_2d_positions))

    def set_limbs_2d_size(self, limbs_2d_size_dict):
        LOGGER.debug('limbs_2d_size_dict:')
        LOGGER.debug(pformat(limbs_2d_size_dict))
        self.root._limbs_2d_size = limbs_2d_size_dict
        LOGGER.debug('self.root._limbs_2d_size:')
        LOGGER.debug(pformat(self.root._limbs_2d_size))

    def set_limbs_3d_positions(self, limbs_3d_positions_dict):
        self.root._limbs_3d_positions = limbs_3d_positions_dict

    def get_2d_position(self):
        LOGGER.info('Getting {} 2d coordinates...'.format(self.name))
        if self.name not in self.normalized_2d_positions:
            LOGGER.info(pformat(self.normalized_2d_positions))
            raise KeyError(
                'Key {} does not exist in self.normalized_2d_positions'.format(
                    self.name))
        _2d_position = self.normalized_2d_positions.get(self.name)
        LOGGER.info('_2d_position: {}'.format(_2d_position))
        if not _2d_position:
            raise ValueError('Unable to get _2d_position')
        return self.revert_2d_position(_2d_position)

    def get_2d_size(self):
        LOGGER.debug('Getting {} 2d size...'.format(self.name))
        _2d_size = self._limbs_2d_size.get(self.name)
        LOGGER.debug('_2d_size: {}'.format(_2d_size))
        if not _2d_size:
            raise ValueError('Unable to get _2d_size')
        return self.revert_2d_position(_2d_size)

    def get_3d_position(self):
        _2d_position = self.get_2d_position()
        if not _2d_position:
            LOGGER.warning('limb instance: {}'.format(self))
            raise exceptions.LimbInstanceError(
                "Limb '{}' has no 2d coordinates.".format(self.name))
        # Add a 0 value on the Z axis
        _2d_position.append(0)
        _3d_position = self.limbs_3d_positions.get(self, _2d_position)
        LOGGER.debug('_3d_position: {}'.format(_3d_position))
        return _3d_position

    def get_matrix(self):
        LOGGER.info('Getting 3d positions...')
        x_pos, y_pos, z_pos = self.get_3d_position()
        LOGGER.info('x_pos: {}'.format(x_pos))
        LOGGER.info('y_pos: {}'.format(y_pos))
        LOGGER.info('z_pos: {}'.format(z_pos))
        return [
            1.0, 0.0, 0.0, 0.0,
            0.0, 1.0, 0.0, 0.0,
            0.0, 0.0, 1.0, 0.0,
            x_pos, y_pos, z_pos, 1.0
        ]

    def get_size(self):
        pass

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

