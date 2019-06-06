import logging
from qtpy import QtWidgets
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import constraint_switch
from supa.tools.lib.ui.tools import ui_tools

reload(selection)
reload(constraint_switch)
reload(ui_tools)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

SPACE = ' ' * 4


class ConstraintSwitchModel(object):
    def __init__(self):
        super(ConstraintSwitchModel, self).__init__()
        self.parent_constraint = True
        self.orient_constraint = False
        self.point_constraint = False
        self.scale_constraint = False

        self.constrained_objects = []
        self.control_object = ''
        self.leader_objects = []
        self.world_leader_state = False
        self.maintain_offset = 2


class ConstraintSwitchUi(QtWidgets.QGroupBox):
    '''
        Constraint Switch
    '''
    @staticmethod
    def get_nice_name_parts(text):
        return [n.capitalize() for n in text.split('_')]

    @staticmethod
    def _get_line_text(input_var):
        output_string = ''
        if type(input_var) is list:
            amount = 0
            plural = False
            if input_var:
                amount = len(input_var)
                if amount > 1:
                    plural = True
            output_string = '{} object{}'.format(amount, 's' * plural)
        else:
            output_string = str(input_var).split('|')[-1]
        return output_string

    @staticmethod
    def _get_tool_tip(input_var):
        if type(input_var) is list:
            return str('- {}'.format('\n- '.join(input_var)))
        else:
            return str(input_var)

    @classmethod
    def _update_line(cls, q_line_edit, variable):
        q_line_edit.setText(cls._get_line_text(variable))
        tool_tip = cls._get_tool_tip(variable)
        if tool_tip:
            q_line_edit.setToolTip(tool_tip)

    def __init__(self, model, title='Constraint Switch', parent=None):
        super(ConstraintSwitchUi, self).__init__(title, parent)

        self.model = model

        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        # Qt ##################################################################
        layout = QtWidgets.QVBoxLayout()

        # Constraint Type
        settings = (
            (self._update_model_parent, self.model.parent_constraint),
            (self._update_model_orient, self.model.orient_constraint),
            (self._update_model_point, self.model.point_constraint),
            (self._update_model_scale, self.model.scale_constraint))
        constraint_types_layout = QtWidgets.QHBoxLayout()
        constraint_types_layout.addWidget(
            QtWidgets.QLabel('Constraint Type(s): '))
        for callback, model_variable in settings:
            constraint_type_layout = QtWidgets.QHBoxLayout()
            label = QtWidgets.QLabel(
                callback.__name__.split('_')[-1].capitalize())

            label.setToolTip(ui_tools.get_tool_tip(callback))

            check_box = QtWidgets.QCheckBox()
            check_box.setChecked(model_variable)
            check_box.stateChanged.connect(callback)
            check_box.setToolTip(ui_tools.get_tool_tip(callback))

            constraint_type_layout.addWidget(check_box)
            constraint_type_layout.addWidget(label)
            constraint_type_layout.addStretch()
            constraint_types_layout.addLayout(constraint_type_layout)
        constraint_types_layout.addStretch()
        layout.addLayout(constraint_types_layout)

        # Item inputs
        grid_layout = QtWidgets.QGridLayout()
        callbacks = (
            (self._update_constrained_objects, self.model.constrained_objects),
            (self._update_control_object, self.model.control_object),
            (self._update_leader_objects, self.model.leader_objects),
        )
        lines = []
        row = 0
        for callback, model_variable in callbacks:
            nice_name = ' '.join(
                self.get_nice_name_parts(callback.__name__)[2:])
            label = QtWidgets.QLabel(nice_name)
            label.setToolTip(ui_tools.get_tool_tip(callback))

            line = QtWidgets.QLineEdit(self._get_line_text(model_variable))
            line.setToolTip(ui_tools.get_tool_tip(callback))
            # line.setMaximumWidth(200)

            button = QtWidgets.QPushButton('<<')
            button.clicked.connect(callback)
            button.setToolTip(ui_tools.get_tool_tip(callback))

            grid_layout.addWidget(label, row, 0)
            grid_layout.addWidget(line, row, 1)
            grid_layout.addWidget(button, row, 2)

            lines.append(line)
            row += 1

        # Add World Leader
        world_leader_layout = QtWidgets.QHBoxLayout()
        world_leader_label = QtWidgets.QLabel('Add World Leader')
        self.world_leader_check_box = QtWidgets.QCheckBox()
        logger.debug(
            'self.model.world_leader_state: {}'.format(
                self.model.world_leader_state))
        self.world_leader_check_box.setChecked(self.model.world_leader_state)
        self.world_leader_check_box.stateChanged.connect(
            self._update_world_leader)

        world_leader_layout.addWidget(self.world_leader_check_box)
        world_leader_layout.addWidget(world_leader_label)

        grid_layout.addLayout(world_leader_layout, row - 1, 3)

        self.constrained_objects_line = lines[0]
        self.control_object_line = lines[1]
        self.leader_objects_line = lines[2]

        # Default Master
        default_leader_label = QtWidgets.QLabel('Default Leader')

        self.default_leader_combo_box = QtWidgets.QComboBox()
        self.default_leader_combo_box.currentIndexChanged.connect(
            self._update_default_leader)

        grid_layout.addWidget(default_leader_label, row, 0)
        grid_layout.addWidget(self.default_leader_combo_box, row, 1)

        maintain_offset_layout = QtWidgets.QHBoxLayout()
        maintain_offset_check_box = QtWidgets.QCheckBox()

        maintain_offset_check_box.setChecked(self.model.maintain_offset)
        maintain_offset_check_box.stateChanged.connect(
            self._update_maintain_offset)
        maintain_offset_label = QtWidgets.QLabel('Maintain Offset')

        maintain_offset_layout.addWidget(maintain_offset_check_box)
        maintain_offset_layout.addWidget(maintain_offset_label)

        maintain_offset_layout.addStretch()

        # Add Constraint Switch Button
        callback = self._add_constraint_switch
        nice_name = ' '.join(self.get_nice_name_parts(callback.__name__))
        add_constraint_switch_button = QtWidgets.QPushButton(nice_name)
        add_constraint_switch_button.clicked.connect(callback)
        add_constraint_switch_button.setToolTip(
            ui_tools.get_tool_tip(callback))

        horizontal_layout = QtWidgets.QHBoxLayout()
        horizontal_layout.addLayout(grid_layout)
        layout.addLayout(horizontal_layout)
        layout.addLayout(maintain_offset_layout)
        layout.addWidget(add_constraint_switch_button)
        layout.addStretch()

        self.setLayout(layout)
        #######################################################################

        self._initialize()

    def _update_default_leader_combo_box(self):
        self.default_leader_combo_box.clear()
        items = [i.split('|')[-1] for i in self.model.leader_objects]
        self.default_leader_combo_box.addItems(items)

    def _update_constrained_objects_line(self):
        self._update_line(
            self.constrained_objects_line, self.model.constrained_objects)

    def _update_control_object_line(self):
        self._update_line(
            self.control_object_line, self.model.control_object)

    def _update_leader_objects_line(self):
        self._update_line(self.leader_objects_line, self.model.leader_objects)
        self._update_default_leader_combo_box()

    def _initialize(self):
        logger = logging.getLogger('_initialize')
        logger.setLevel(logging.DEBUG)

        self._update_constrained_objects_line()
        self._update_control_object_line()
        self._update_world_leader()
        self._update_leader_objects_line()

    def _update_model_parent(self, state):
        self.model.parent_constraint = state

    def _update_model_orient(self, state):
        self.model.orient_constraint = state

    def _update_model_point(self, state):
        self.model.point_constraint = state

    def _update_model_scale(self, state):
        self.model.scale_constraint = state

    def _update_control_object(self):
        '''
        Item that will hold the enum attribute that allows the switching
        '''
        control_objects = selection.get_selected_transforms()
        if control_objects:
            if len(control_objects) > 1:
                LOGGER.warning(
                    'More than one objects are selected, but only one control '
                    'object at a time can be provided. Only the first selected'
                    ' object will be used.')
            self.model.control_object = control_objects[0]
            self._update_control_object_line()
            # self.control_object_line.setToolTip(self.model.control_object)

    def _update_constrained_objects(self):
        constrained_objects = selection.get_selected_transforms()
        if constrained_objects:
            self.model.constrained_objects = constrained_objects
        self._update_constrained_objects_line()

    def _update_leader_objects(self):
        leader_objects = selection.get_selected_transforms()
        if not leader_objects:
            LOGGER.error('Please select some leader objects first.')
            return False
        for constrained_object in self.model.constrained_objects:
            if constrained_object in leader_objects:
                LOGGER.warning(
                    "constrained_object '{}' can not be its own leader."
                    .format(self.model.constrained_object))
                leader_objects.remove(constrained_object)

        self.model.leader_objects = leader_objects
        self._update_world_leader()
        self._update_leader_objects_line()

    def _update_world_leader(self, state=None):
        logger = logging.getLogger('_update_world_leader')
        logger.setLevel(logging.INFO)

        world_leader = 'World'
        if state is None:
            state = self.world_leader_check_box.isChecked()
        if state and world_leader not in self.model.leader_objects:
            logger.debug('Adding World leader...')
            self.model.leader_objects.insert(0, world_leader)
        elif not state and world_leader in self.model.leader_objects:
            logger.debug('Removing World leader...')
            self.model.leader_objects.remove(world_leader)
        self.model.world_leader_state = state
        logger.debug(
            'self.model.world_leader_state: {}'.format(
                self.model.world_leader_state))
        self._update_leader_objects_line()

    def _update_default_leader(self, index):
        logger = logging.getLogger('_update_default_leader')
        logger.setLevel(logging.INFO)

        self.model.default_leader = index
        LOGGER.debug('self.model.default_leader is now: {}'.format(index))

    def _update_maintain_offset(self, state):
        logger = logging.getLogger('_update_maintain_offset')
        logger.setLevel(logging.DEBUG)

        self.model.maintain_offset = state
        logger.debug(
            'self.model.maintain_offset: {}'.format(
                self.model.maintain_offset))

    def _add_constraint_switch(self):
        logger = logging.getLogger('_add_constraint_switch')
        logger.setLevel(logging.INFO)

        logger.debug('Adding constraint switch of type(s):')

        # Constraint Type(s)
        constraint_types = []
        variables = (
            ('parent', self.model.parent_constraint),
            ('orient', self.model.orient_constraint),
            ('point', self.model.point_constraint),
            ('scale', self.model.scale_constraint),
        )
        for label, variable in variables:
            if variable:
                logger.debug('{}- {}'.format(SPACE, label))
                constraint_types.append(label)

        # Constrained Objects
        logger.debug(
            'self.model.constrained_objects:')
        for constrained_object in self.model.constrained_objects:
            logger.debug('{}- {}'.format(SPACE, constrained_object))

        # Control Object
        logger.debug('self.model.control_object:')
        logger.debug('{}- {}'.format(SPACE, self.model.control_object))

        # Leader Objects
        logger.debug(
            'self.model.leader_objects:')
        for leader_object in self.model.leader_objects:
            logger.debug('{}- {}'.format(SPACE, leader_object))

        # Default Leader Index
        logger.debug('self.model.default_leader:')
        logger.debug('{}- {}'.format(SPACE, self.model.default_leader))

        logger.debug(
            'self.model.leader_objects (before):')
        for leader_object in self.model.leader_objects:
            logger.debug('{}- {}'.format(SPACE, leader_object))
        constraint_switch.constraint_switch(
            constraint_types=constraint_types,
            leader_items=self.model.leader_objects,
            constrained_items=self.model.constrained_objects,
            control_object=self.model.control_object,
            default_leader_index=self.model.default_leader,
            maintain_offset=self.model.maintain_offset)
        logger.debug(
            'self.model.leader_objects (after):')
        for leader_object in self.model.leader_objects:
            logger.info('{}- {}'.format(SPACE, leader_object))
