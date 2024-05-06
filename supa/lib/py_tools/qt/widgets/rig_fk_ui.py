"""Rig Fk Ui Module."""
from qtpy import QtWidgets

from smks_core.maya.rigging.rig_fk_chain import RigFkChain
from smks_core.python.properties import ctrl_property
from supa.lib.py_tools.qt import smart_widgets as sw, holders


class RigFkChainUi(QtWidgets.QWidget):
    """Rig Fk Chain."""
    default_add_mult_state = ctrl_property('default_add_mult_state')
    default_add_controllers_state = ctrl_property(
        'default_add_controllers_state')
    default_root_item = ctrl_property('default_root_item')
    default_leader_objects = ctrl_property('default_leader_objects')

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super(RigFkChainUi, self).__init__(*args, **kwargs)
        self.controller = controller

        self.setLayout(QtWidgets.QVBoxLayout())

        # Item inputs
        v_layout = QtWidgets.QVBoxLayout()
        settings = (
            ('fk_chain', True),
            ('root', False),
            ('sequence', True)
        )

        holder_widgets = []
        for icon, multi in settings:
            holder = holders.SmartHolder(
                icon=icon,
                item_type='transform',
                # callback=callback,
                multi=multi)
            v_layout.addWidget(holder)
            holder_widgets.append(holder)

        self.leader_objects_holder = holder_widgets[0]
        self.root_item_holder = holder_widgets[1]
        self.items_sequence_holder = holder_widgets[2]

        cb_layout = QtWidgets.QHBoxLayout()
        settings = (
            ('Add Mult', self.default_add_mult_state),
            ('Add Controllers', self.default_add_controllers_state),
        )
        for label, default_value in settings:
            check_box = QtWidgets.QCheckBox()
            check_box.setChecked(default_value)
            cb_layout.addWidget(check_box)

        rig_ik_chain_button = sw.ExpandingButton(
            self._rig_fk_chain, sw.SmartIcon('fk_chain'))

        self.layout().addLayout(v_layout)
        self.layout().addLayout(cb_layout)
        self.layout().addWidget(rig_ik_chain_button)
        self.layout().addStretch()
        #######################################################################

        self._initialize()

    def _initialize(self):
        self.root_item_holder.set(self.default_root_item)
        self.leader_objects_holder.set(self.default_leader_objects)

    @property
    def root_item(self):
        return self.root_item_holder.get()

    @property
    def leader_objects(self):
        return self.leader_objects_holder.get()

    @property
    def items_sequence(self):
        """
        Use the optionnal item sequence if items are not all part of the same
        simple hierarchy chain.
        """
        return self.items_sequence_holder.get()

    @property
    def add_mult(self):
        return self.add_mult_cb.isChecked()

    @property
    def add_controllers(self):
        return self.add_controllers_cb.isChecked()

    def _rig_fk_chain(self):
        """
        Create controllers for selected joints that drive the entire chain
        example: Drive a chain of 30 joints with only 5 leader controllers
        """
        builder = RigFkChain(masters=self.controller.leader_items,
                             root_override=self.controller.root_item,
                             items_sequence=self.controller.items_sequence,
                             add_mult=self.controller.add_mult,
                             add_controllers=self.controller.add_controllers)
        builder.run()
