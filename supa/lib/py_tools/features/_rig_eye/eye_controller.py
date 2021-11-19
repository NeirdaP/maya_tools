"""Eye building module."""

from smks_core.utils.python import logging_tools
from smks_core.utils.python import math_tools
from smks_core.utils.maya import decorators
from smks_core.utils.maya import hierarchy
from smks_core.utils.maya import joints
from smks_core.utils.maya import naming
from smks_core.utils.maya import xforms
from smks_core.rigging.eye import eye_builder
from . import eye_model
# from supa.lib.py_tools.qt.dialogs import MayaDockableDialog

SPACE = ' ' * 4


class EyeController(object):
    """Create a Controller instance that can Rig an Eye."""

    # ______        _                _
    # | ___ \      (_)              | |
    # | |_/ / _ __  _ __   __  __ _ | |_   ___
    # |  __/ | '__|| |\ \ / / / _` || __| / _ \
    # | |    | |   | | \ V / | (_| || |_ |  __/
    # \_|    |_|   |_|  \_/   \__,_| \__| \___|
    def __init__(self, center_item, tip_item):
        """Constructor."""
        super(EyeController, self).__init__()

        self.model = eye_model.EyeModel()
        self.builder = eye_builder.EyeBuilder(self.model)
        self._set_inputs(center_item, tip_item)

    def _set_inputs(self, center_item, tip_item):
        self.model.center_item = center_item
        self.model.tip_item = tip_item
        self.builder._check_input_items(center_item, tip_item)

        # Base Name
        LOGGER.debug("Getting base_name from center_item...")
        self.model.base_name = naming.get_base_name(center_item)
        LOGGER.debug(
            '{}self.model.base_name: {}'.format(SPACE, self.model.base_name))

        # Radius
        LOGGER.debug("Getting radius and axis from center and tip items...")
        self.model.radius = xforms.get_distance_between_items(
            center_item, tip_item)
        LOGGER.debug(
            '{}self.model.radius: {}'.format(SPACE, self.model.radius))

        # Axis
        LOGGER.debug("Getting axis from center and tip items...")
        self.model.axis = joints.get_smart_main_axis(center_item, tip_item)
        LOGGER.debug(
            '{}self.model.axis: {}'.format(SPACE, self.model.axis))

        # Sign
        LOGGER.debug("Getting sign from self.axis...")
        self.model.sign = math_tools.get_sign(self.model.axis)
        LOGGER.debug('{}self.model.sign: {}'.format(SPACE, self.model.sign))

        LOGGER.debug("Getting center_item_parent...")
        self.model.center_item_parent = hierarchy.get_parent(center_item)
        LOGGER.debug(
            '{}self.model.center_item_parent: {}'.format(
                SPACE, self.model.center_item_parent))

    @staticmethod
    def _set_global_name(*name_parts):
        return '_'.join(name_parts)

    # def _check_global_groups(self):
    #     """Create non-existing groups."""
    #     grps = self.builder.create_non_existing_groups(self.global_groups)
    #     self.global_setup_grp, self.model.global_anim_grp = grps

    # @property
    # def global_groups(self):
    #     return self.model.global_groups

    # @property
    # def global_setup_grp(self):
    #     return self.model.global_setup_grp

    # @property
    # def global_anim_grp(self):
    #     return self.model.global_anim_grp

    # ______         _      _  _
    # | ___ \       | |    | |(_)
    # | |_/ / _   _ | |__  | | _   ___
    # |  __/ | | | || '_ \ | || | / __|
    # | |    | |_| || |_) || || || (__
    # \_|     \__,_||_.__/ |_||_| \___|
    @decorators.undoable
    def rig_eye(self):
        """Rig Eye."""

        # self._check_global_groups()
        self.builder.create_items()
        self.builder.add_attrs()
        self.builder.create_nodes()
        self.model.update_node_settings()
        self.builder.set_nodes()
        self.builder.connect()
        LOGGER.debug('{} Rigged Successfully'.format(self.model.base_name))
        return True
