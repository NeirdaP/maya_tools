"""Rig Fk Ui Module."""
from smks_core.utils.python import logging_tools
from qtpy import QtWidgets
from supa.lib.py_tools.qt import smart_widgets as sw, holders
from smks_core.rigging import rig_fk_chain

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


class RigFkChainModel(object):
    """Rig Fk Chain Model."""

    def __init__(self):
        """Constructor."""
        super(RigFkChainModel, self).__init__()
        self.root_item = ''
        self.leader_objects = []
        self.items_sequence = []
        self.add_mult = 1
        self.add_controllers = 1


class RigFkChainUi(QtWidgets.QWidget):
    """Rig Fk Chain."""

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super(RigFkChainUi, self).__init__(*args, **kwargs)
        self.controller = controller
        self.model = self.controller.model

        # Qt ##################################################################
        layout = QtWidgets.QVBoxLayout()

        # Item inputs
        v_layout = QtWidgets.QVBoxLayout()
        callbacks = (
            (self._update_leader_objects, 'fk_chain', True),
            (self._update_root_item, 'root', False),
            (self._update_items_sequence, 'sequence', True)
        )
        # row = 0
        holder_widgets = []
        for callback, icon, multi in callbacks:
            holder = holders.SmartHolder(
                icon=icon,
                item_type='transform',
                callback=callback,
                multi=multi)
            v_layout.addWidget(holder)
            holder_widgets.append(holder)

        self.leader_objects_holder = holder_widgets[0]
        self.root_item_holder = holder_widgets[1]
        self.items_sequence_holder = holder_widgets[2]

        add_mult_check_box = QtWidgets.QCheckBox('Add Mult')
        add_mult_check_box.stateChanged.connect(self._update_add_mult)
        add_mult_check_box.setChecked(self.model.add_mult)

        add_controllers_check_box = QtWidgets.QCheckBox('Add Controllers')
        add_controllers_check_box.stateChanged.connect(
            self._update_add_controllers)
        add_controllers_check_box.setChecked(self.model.add_controllers)

        rig_ik_chain_button = sw.ExpandingButton(
            self._rig_fk_chain, sw.SmartIcon('fk_chain'))

        cb_layout = QtWidgets.QHBoxLayout()
        cb_layout.addWidget(add_mult_check_box)
        cb_layout.addWidget(add_controllers_check_box)

        layout.addLayout(v_layout)
        layout.addLayout(cb_layout)
        layout.addWidget(rig_ik_chain_button)
        layout.addStretch()

        self.setLayout(layout)
        #######################################################################

        self._initialize()

    def _update_root_item_holder(self):
        self.root_item_holder.set(self.model.root_item)

    def _update_leader_objects_holder(self):
        self.leader_objects_holder.set(self.model.leader_objects)

    def _initialize(self):
        self._update_root_item_holder()
        self._update_leader_objects_holder()

    def _update_root_item(self):
        self.model.root_item = self.root_item_holder.get()

    def _update_leader_objects(self):
        self.model.leader_objects = self.leader_objects_holder.get()

    def _update_items_sequence(self):
        """
        Use the optionnal item sequence if items are not all part of the same
        simple hierarchy chain.
        """
        self.model.items_sequence = self.items_sequence_holder.get()

    def _update_add_mult(self, state):
        self.model.add_mult = state
        LOGGER.debug('self.model.add_mult: {}'.format(self.model.add_mult))

    def _update_add_controllers(self, state):
        self.model.add_controllers = state
        LOGGER.debug('self.model.add_controllers: {}'.format(
            self.model.add_controllers))

    def _rig_fk_chain(self):
        """
        Create controllers for selected joints that drive the entire chain
        example: Drive a chain of 30 joints with only 5 leader controllers
        """
        builder = rig_fk_chain.RigFkChain(
            masters=self.model.leader_objects,
            root_override=self.model.root_item,
            items_sequence=self.model.items_sequence,
            add_mult=self.model.add_mult,
            add_controllers=self.model.add_controllers)
        builder.run()
