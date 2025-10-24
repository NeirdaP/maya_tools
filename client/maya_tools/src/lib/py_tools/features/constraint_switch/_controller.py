# Core
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.rigging.constraint_switches import (
    add_constraint_switch)
from smks_core.src.smks_utils.python.properties import model_property

# Maya Tools
from maya_tools.src.lib.py_tools.base_mvc_pattern.controller import (
    BaseMVCController)


class ConstraintSwitchController(BaseMVCController):
    def __init__(self, model, view):
        super().__init__(model, view)

        self.print_model()
        self.view.show()

    world_leader_state = model_property('world_leader_state', False)
    maintain_offset = model_property('maintain_offset', False)
    parent_constraint_state = model_property('parent_constraint_state', True)
    point_constraint_state = model_property('point_constraint_state', True)
    orient_constraint_state = model_property('orient_constraint_state', True)
    scale_constraint_state = model_property('scale_constraint_state', True)
    constrained_items = model_property('constrained_items', [])
    control_item = model_property('control_item', '')
    leader_items = model_property('leader_items', [])
    default_leader_index = model_property('default_leader_index', 0)
    # leader = model_property('leader', 0)

    def update_world_leader(self, state=None):
        """
        Update the leader_items list property considering the given state
        :param state: state signal passed from self.world_leader_check_box
        :type state: bool
        :return:
        :rtype:
        """
        world_leader = 'World'
        if state is None:
            state = self.world_leader_check_box.isChecked()
        if state and world_leader not in self.leader_items:
            LOGGER.info('Adding World leader...')
            self.leader_items.insert(0, world_leader)
        elif not state and world_leader in self.leader_items:
            LOGGER.info('Removing World leader...')
            self.leader_items.remove(world_leader)
        self.world_leader_state = state
        LOGGER.info('self.world_leader_state: {}'.format(
            self.world_leader_state))

    def add_constraint_switch(self):
        LOGGER.debug('Adding constraint switch of type(s):')

        # Constraint Type(s)
        constraint_types = []
        variables = (
            ('parent', self.parent_constraint_state),
            ('orient', self.orient_constraint_state),
            ('point', self.point_constraint_state),
            ('scale', self.scale_constraint_state),
        )
        for label, variable in variables:
            if variable:
                LOGGER.info('{}- {}'.format(SPACE, label))
                constraint_types.append(label)

        # Constrained Objects
        LOGGER.info('self.constrained_items:')
        for constrained_item in self.constrained_items:
            LOGGER.info('{}- {}'.format(SPACE, constrained_item))

        # Control Object
        LOGGER.info('self.control_item:')
        LOGGER.info('{}- {}'.format(SPACE, self.control_item))

        # Leader Objects
        LOGGER.info('self.leader_items:')
        for leader_item in self.leader_items:
            LOGGER.info('{}- {}'.format(SPACE, leader_item))

        # Default Leader Index
        LOGGER.info('self.default_leader:')
        LOGGER.info('{}- {}'.format(SPACE, self.default_leader_index))

        LOGGER.info('self.leader_items (before):')
        for leader_item in self.leader_items:
            LOGGER.info('{}- {}'.format(SPACE, leader_item))
        add_constraint_switch(constraint_types=constraint_types,
                              leader_items=self.leader_items,
                              constrained_items=self.constrained_items,
                              control_object=self.control_item,
                              default_leader_index=self.default_leader_index,
                              maintain_offset=self.maintain_offset)
        LOGGER.info('self.leader_items (after):')
        for leader_item in self.leader_items:
            LOGGER.info('{}- {}'.format(SPACE, leader_item))


