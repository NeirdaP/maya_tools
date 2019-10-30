import logging
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt import utils
from supa.tools.lib.py_tools.maya import selection, constraint

# reload(sw)
# reload(ressources_manager)
# reload(utils)
# reload(selection)
# reload(constraint)


SPACE = ' ' * 4


class MassConstrainUiModel(object):
    """Mass Constrain Ui Model."""

    def __init__(self):
        super(MassConstrainUiModel, self).__init__()
        self.parent_constraint = True
        self.orient_constraint = False
        self.point_constraint = False
        self.scale_constraint = False

        self.constrained_objects = []
        self.control_object = ''
        self.leader_object = []
        self.world_leader_state = False
        self.maintain_offset = 2


class MassConstrainUi(QtWidgets.QWidget):
    """Constraint Switch."""

    @staticmethod
    def _get_nice_name_parts(text):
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

    def __init__(self, model, parent=None):
        """Constructor."""
        super(MassConstrainUi, self).__init__(parent)

        self.model = model

        # Qt ##################################################################
        layout = QtWidgets.QVBoxLayout()

        # Constraint Type
        settings = (
            (self._update_model_parent, self.model.parent_constraint),
            (self._update_model_orient, self.model.orient_constraint),
            (self._update_model_point, self.model.point_constraint),
            (self._update_model_scale, self.model.scale_constraint))
        constraint_types_layout = QtWidgets.QHBoxLayout()
        # constraint_types_layout.addWidget(
        #     QtWidgets.QLabel('Constraint Type(s): '))
        for callback, model_variable in settings:
            constraint_type_layout = QtWidgets.QHBoxLayout()
            label = QtWidgets.QLabel(
                callback.__name__.split('_')[-1].capitalize())

            label.setToolTip(utils.get_tool_tip(callback))

            check_box = QtWidgets.QCheckBox()
            check_box.setChecked(model_variable)
            check_box.stateChanged.connect(callback)
            check_box.setToolTip(utils.get_tool_tip(callback))

            constraint_type_layout.addWidget(check_box)
            constraint_type_layout.addWidget(label)
            constraint_type_layout.addStretch()
            constraint_types_layout.addLayout(constraint_type_layout)
        constraint_types_layout.addStretch()
        layout.addLayout(constraint_types_layout)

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
        callback = self._mass_constrain_items
        add_constraint_switch_button = sw.ExpandingButton(
            callback, sw.SmartIcon('constraint'))
        nice_name = ' '.join(self._get_nice_name_parts(callback.__name__))

        layout.addLayout(maintain_offset_layout)
        layout.addWidget(add_constraint_switch_button)
        layout.addStretch()

        self.setLayout(layout)
        #######################################################################

    def _update_model_parent(self, state):
        self.model.parent_constraint = state

    def _update_model_orient(self, state):
        self.model.orient_constraint = state

    def _update_model_point(self, state):
        self.model.point_constraint = state

    def _update_model_scale(self, state):
        self.model.scale_constraint = state

    def _update_maintain_offset(self, state):
        self.model.maintain_offset = state
        logging.debug(
            'self.model.maintain_offset: {}'.format(
                self.model.maintain_offset))

    def _mass_constrain_items(self):
        """
        Mass Constain Items:

        Select all follower items you want to constrain and a leader item last.
        """
        constraint.mass_constraint(
            parentConstraint=self.model.parent_constraint,
            pointConstraint=self.model.point_constraint,
            orientConstraint=self.model.orient_constraint,
            scaleConstraint=self.model.scale_constraint,
            maintainOffset=self.model.maintain_offset)
