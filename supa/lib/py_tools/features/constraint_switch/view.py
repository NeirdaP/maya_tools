from qtpy import QtWidgets
from smks_core.logging import LOGGER
from smks_core.utils.python.properties import ctrl_property
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCDialog
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCWidget
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import utils


class ConstraintSwitchDialog(AbstractMVCDialog):
    ui_name = 'Constraint Switch Dialog'
    icon_name = 'constraint_switch_dialog'

    def __init__(self, *args, **kwargs):
        super(ConstraintSwitchDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = ConstraintSwitchWidget()
        self.layout().addWidget(self.widget)


class ConstraintSwitchWidget(AbstractMVCWidget):
    """Add Constraint Switch."""

    parent_constraint_state = ctrl_property('parent_constraint_state')
    orient_constraint_state = ctrl_property('orient_constraint_state')
    point_constraint_state = ctrl_property('point_constraint_state')
    scale_constraint_state = ctrl_property('scale_constraint_state')
    control_item = ctrl_property('control_item', '')
    constrained_items = ctrl_property('constrained_items', [])
    leader_items = ctrl_property('leader_items', [])
    world_leader_state = ctrl_property('world_leader_state', False)
    maintain_offset = ctrl_property('maintain_offset', False)
    selected_transforms = ctrl_property('selected_transforms', [])
    default_leader_index = ctrl_property('default_leader_index', 0)
    # leader = ctrl_property('leader', 0)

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
            # get rid of pymel type by forcing type to str()
            str_input_list = [str(_) for _ in input_var]
            return str('- {}'.format('\n- '.join(str_input_list)))
        else:
            return str(input_var)

    @classmethod
    def _update_line(cls, q_line_edit, variable):
        # valid_types = (str, unicode, list)
        # if type(variable) not in valid_types:
        #     raise TypeError(
        #         'variable should be of type {}, got {}'.format(
        #             valid_types, type(variable)))
        q_line_edit.setText(cls._get_line_text(variable))
        tool_tip = cls._get_tool_tip(variable)
        if tool_tip:
            q_line_edit.setToolTip(tool_tip)

    def __init__(self, *args, **kwargs):
        super(ConstraintSwitchWidget, self).__init__(*args, **kwargs)
        self._controller = None

        # Qt ##################################################################
        self.setLayout(QtWidgets.QVBoxLayout())

        # Constraint Type
        settings = (
            self._update_model_parent,
            self._update_model_orient,
            self._update_model_point,
            self._update_model_scale,
        )
        constraint_types_layout = QtWidgets.QHBoxLayout()
        constraint_types_layout.addWidget(
            QtWidgets.QLabel('Constraint Type(s): '))
        check_boxes = []
        for callback in settings:
            constraint_type_layout = QtWidgets.QHBoxLayout()
            label = QtWidgets.QLabel(
                callback.__name__.split('_')[-1].capitalize())

            label.setToolTip(utils.get_tool_tip(callback))

            check_box = QtWidgets.QCheckBox()

            check_box.stateChanged.connect(callback)
            check_box.setToolTip(utils.get_tool_tip(callback))

            constraint_type_layout.addWidget(check_box)
            constraint_type_layout.addWidget(label)
            constraint_type_layout.addStretch()
            constraint_types_layout.addLayout(constraint_type_layout)
            check_boxes.append(check_box)

        self.parent_cb = check_boxes[0]
        self.orient_cb = check_boxes[1]
        self.point_cb = check_boxes[2]
        self.scale_cb = check_boxes[3]

        constraint_types_layout.addStretch()
        self.layout().addLayout(constraint_types_layout)

        # Item inputs
        grid_layout = QtWidgets.QGridLayout()
        callbacks = (
            self._update_constrained_items,
            self._update_control_item,
            self._update_leader_items,
        )
        lines = []
        for row, callback in enumerate(callbacks):
            # get nice name from the end of the callbacks' name
            nice_name = ' '.join(
                self.get_nice_name_parts(callback.__name__)[2:])
            label = QtWidgets.QLabel(nice_name)
            line = QtWidgets.QLineEdit()
            button = QtWidgets.QPushButton('<<')
            button.clicked.connect(callback)

            for widget in label, line, button:
                widget.setToolTip(utils.get_tool_tip(callback))

            grid_layout.addWidget(label, row, 0)
            grid_layout.addWidget(line, row, 1)
            grid_layout.addWidget(button, row, 2)

            lines.append(line)

        # Add World Leader
        world_leader_layout = QtWidgets.QHBoxLayout()
        world_leader_label = QtWidgets.QLabel('Add World Leader')
        self.world_leader_check_box = QtWidgets.QCheckBox()

        self.world_leader_check_box.stateChanged.connect(
            self._update_world_leader)

        world_leader_layout.addWidget(self.world_leader_check_box)
        world_leader_layout.addWidget(world_leader_label)

        grid_layout.addLayout(world_leader_layout, row - 1, 3)

        self.constrained_items_line = lines[0]
        self.control_item_line = lines[1]
        self.leader_items_line = lines[2]

        # Default Master
        default_leader_label = QtWidgets.QLabel('Default Leader')

        self.default_leader_combo_box = QtWidgets.QComboBox()
        self.default_leader_combo_box.currentIndexChanged.connect(
            self._update_default_leader)

        row += 1
        grid_layout.addWidget(default_leader_label, row, 0)
        grid_layout.addWidget(self.default_leader_combo_box, row, 1)

        maintain_offset_layout = QtWidgets.QHBoxLayout()
        self.maintain_offset_check_box = QtWidgets.QCheckBox()
        self.maintain_offset_check_box.stateChanged.connect(
            self._update_maintain_offset)
        maintain_offset_label = QtWidgets.QLabel('Maintain Offset')

        maintain_offset_layout.addWidget(self.maintain_offset_check_box)
        maintain_offset_layout.addWidget(maintain_offset_label)

        maintain_offset_layout.addStretch()

        # Add Constraint Switch Button
        callback = self._add_constraint_switch
        add_constraint_switch_button = sw.ExpandingButton(
            callback, sw.SmartIcon('constraint_switch'))

        horizontal_layout = QtWidgets.QHBoxLayout()
        horizontal_layout.addLayout(grid_layout)
        self.layout().addLayout(horizontal_layout)
        self.layout().addLayout(maintain_offset_layout)
        self.layout().addWidget(add_constraint_switch_button)
        self.layout().addStretch()
        #######################################################################

        # self._initialize()

    # @property
    # def leader_items(self):
    #     self.default_leader_combo_box.addItems(items)
    #     return []

    # leader_items
    #
    # @property
    # def constrained_items(self):
    #     return self.
    #
    # @property
    # def control_item(self):
    #     return self.
    #
    # @property
    # def maintain_offset(self):
    #     return self.

    def _update_default_leader_combo_box(self):
        self.default_leader_combo_box.clear()
        items = [i.split('|')[-1] for i in self.leader_items]
        self.default_leader_combo_box.addItems(items)

    def _update_constrained_items_line(self):
        self._update_line(
            self.constrained_items_line, self.constrained_items)

    def _update_control_item_line(self):
        self._update_line(
            self.control_item_line, self.control_item)

    def _update_leader_items_line(self):
        self._update_line(self.leader_items_line, self.leader_items)
        self._update_default_leader_combo_box()

    def _initialize(self):
        self._update_constrained_items_line()
        self._update_control_item_line()
        self._update_world_leader()
        self._update_leader_items_line()

    def _update_model_parent(self, state):
        self.parent_constraint = state
        LOGGER.info('self.parent_constraint: {}'.format(self.parent_constraint))

    def _update_model_orient(self, state):
        self.orient_constraint = state
        LOGGER.info('self.orient_constraint: {}'.format(self.orient_constraint))

    def _update_model_point(self, state):
        self.point_constraint = state
        LOGGER.info('self.point_constraint: {}'.format(self.point_constraint))

    def _update_model_scale(self, state):
        self.scale_constraint = state
        LOGGER.info('self.scale_constraint: {}'.format(self.scale_constraint))

    def _update_control_item(self):
        """
        Item that will hold the enum attribute that allows the switching
        """
        control_items = self.selected_transforms
        if control_items:
            if len(control_items) > 1:
                LOGGER.warning(
                    'More than one items are selected, but only one control '
                    'item at a time can be provided. Only the first selected'
                    ' item will be used.')
            self.control_item = control_items[0]
            self._update_control_item_line()
            # self.control_item_line.setToolTip(self.control_item)

    def _update_constrained_items(self):
        constrained_items = self.selected_transforms
        if constrained_items:
            self.constrained_items = constrained_items
        self._update_constrained_items_line()

    def _update_leader_items(self):
        """
        Update the leader_items list property
        :return:
        :rtype:
        """
        LOGGER.info('Updating leader_items...')
        leader_items = self.selected_transforms
        if not leader_items:
            LOGGER.error('Please select some leader items first.')
            return False
        for constrained_item in self.constrained_items:
            if constrained_item in leader_items:
                LOGGER.warning(
                    "constrained_item '{}' can not be its own leader."
                    .format(self.constrained_item))
                leader_items.remove(constrained_item)

        self.leader_items = leader_items
        self._update_world_leader()
        self._update_leader_items_line()

    def _update_world_leader(self, state=None):
        """
        Update the leader_items list property considering the given state
        of world_leader_check_box
        :param state: state signal passed from self.world_leader_check_box
        :type state: bool
        :return:
        :rtype:
        """
        if state is None:
            state = self.world_leader_check_box.isChecked()
        self.controller.update_world_leader(state)
        self._update_leader_items_line()

    def _update_default_leader(self, index):
        self.default_leader_index = index
        LOGGER.info('self.default_leader is now: {}'.format(
            self.default_leader_index))

    def _update_maintain_offset(self, state):
        self.maintain_offset = state
        LOGGER.info('self.maintain_offset: {}'.format(self.maintain_offset))

    def _add_constraint_switch(self):
        self.controller.add_constraint_switch()

    def _update_parent_constraint_state(self, state):
        self.parent_constraint_state = state

    def _update_orient_constraint_state(self, state):
        self.orient_constraint_state = state

    def _update_point_constraint_state(self, state):
        self.point_constraint_state = state

    def _update_scale_constraint_state(self, state):
        self.scale_constraint_state = state

    def set_controller(self, controller):
        self._controller = controller

        self.parent_cb.setChecked(self.parent_constraint_state)
        self.parent_cb.stateChanged.connect(
            self._update_parent_constraint_state)

        self.orient_cb.setChecked(self.orient_constraint_state)
        self.orient_cb.stateChanged.connect(
            self._update_orient_constraint_state)

        self.point_cb.setChecked(self.point_constraint_state)
        self.point_cb.stateChanged.connect(self._update_point_constraint_state)

        self.scale_cb.setChecked(self.scale_constraint_state)
        self.scale_cb.stateChanged.connect(self._update_scale_constraint_state)

        settings = (
            (self.constrained_items_line, self.constrained_items),
            (self.control_item_line, self.control_item),
            (self.leader_items_line, self.leader_items),
        )
        for line_edit, model_variable in settings:
            self._get_line_text(model_variable)

        LOGGER.debug('self.world_leader_state: {}'.format(
            self.world_leader_state))
        self.world_leader_check_box.setChecked(self.world_leader_state)
        self.maintain_offset_check_box.setChecked(self.maintain_offset)

        self._initialize()
