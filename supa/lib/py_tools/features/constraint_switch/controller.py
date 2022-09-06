from smks_core.logging import LOGGER, SPACE
from smks_core.utils.python.properties import model_property
from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    MayaMVCController
from smks_core.rigging import constraint_switch


class ConstraintSwitchController(MayaMVCController):
    def __init__(self, model, view):
        super(ConstraintSwitchController, self).__init__(model, view)
        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    world_leader_state = model_property('world_leader_state', False)
    maintain_offset = model_property('maintain_offset', False)
    parent_constraint_state = model_property('parent_constraint_state', True)
    point_constraint_state = model_property('point_constraint_state', True)
    orient_constraint_state = model_property('orient_constraint_state', True)
    scale_constraint_state = model_property('scale_constraint_state', True)
    constrained_objects = model_property('constrained_objects', [])
    control_object = model_property('control_object', '')
    leader_items = model_property('leader_items', [])
    default_leader_index = model_property('default_leader_index', 0)
    # leader = model_property('leader', 0)

    def update_world_leader(self, state=None):
        """
        Update the leader_objects list property considering the given state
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
        LOGGER.info('self.constrained_objects:')
        for constrained_object in self.constrained_objects:
            LOGGER.info('{}- {}'.format(SPACE, constrained_object))

        # Control Object
        LOGGER.info('self.control_object:')
        LOGGER.info('{}- {}'.format(SPACE, self.control_object))

        # Leader Objects
        LOGGER.info('self.leader_objects:')
        for leader_object in self.leader_items:
            LOGGER.info('{}- {}'.format(SPACE, leader_object))

        # Default Leader Index
        LOGGER.info('self.default_leader:')
        LOGGER.info('{}- {}'.format(SPACE, self.default_leader_index))

        LOGGER.info(
            'self.leader_objects (before):')
        for leader_object in self.leader_items:
            LOGGER.info('{}- {}'.format(SPACE, leader_object))
        constraint_switch.constraint_switch(
            constraint_types=constraint_types,
            leader_items=self.leader_items,
            constrained_items=self.constrained_objects,
            control_object=self.control_object,
            default_leader_index=self.default_leader_index,
            maintain_offset=self.maintain_offset)
        LOGGER.info('self.leader_objects (after):')
        for leader_object in self.leader_items:
            LOGGER.info('{}- {}'.format(SPACE, leader_object))


