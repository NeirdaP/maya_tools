"""Rig Fk Ui Module."""
import logging
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import smart_widgets as sw, holders
from supa.tools.lib.py_tools.qt import utils
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import rig_fk_chain

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

SPACE = ' ' * 4


class RigFkChainModel(object):
    """Rig Fk Chain Model."""

    def __init__(self):
        """Constructor."""
        super(RigFkChainModel, self).__init__()
        self.root_item = ''
        self.leader_objects = []
        self.add_mult = 0


class RigFkChainUi(QtWidgets.QWidget):
    """Rig Fk Chain."""

    def __init__(self, model, parent=None):
        """Constructor."""
        super(RigFkChainUi, self).__init__(parent=parent)

        self.model = model

        # Qt ##################################################################
        layout = QtWidgets.QVBoxLayout()

        # Item inputs
        v_layout = QtWidgets.QVBoxLayout()
        callbacks = (
            (self._update_leader_objects, 'fk_chain', True),
            (self._update_root_item, 'root', False),
        )
        row = 0
        holder_widgets = []
        for callback, icon, multi in callbacks:
            holder = holders.SmartHolder(
                icon=icon,
                item_type='transform',
                callback=callback,
                multi=multi)
            v_layout.addWidget(holder)
            holder_widgets.append(holder)

        self.leader_objects_line, self.root_item_line = holder_widgets

        add_mult_check_box = QtWidgets.QCheckBox('Add Mult')
        add_mult_check_box.stateChanged.connect(self._update_add_mult)
        add_mult_check_box.setChecked(self.model.add_mult)

        rig_ik_chain_button = sw.ExpandingButton(
            self._rig_fk_chain, sw.SmartIcon('fk_chain'))

        layout.addLayout(v_layout)
        layout.addWidget(add_mult_check_box)
        layout.addWidget(rig_ik_chain_button)
        layout.addStretch()

        self.setLayout(layout)
        #######################################################################

        self._initialize()

    def _update_root_item_line(self):
        self.root_item_line.set(self.model.root_item)

    def _update_leader_objects_line(self):
        self.leader_objects_line.set_multi(self.model.leader_objects)

    def _initialize(self):
        self._update_root_item_line()
        self._update_leader_objects_line()


    def _update_root_item(self):
        self.model.root_item = self.root_item_line.get()

    def _update_leader_objects(self):
        self.model.leader_objects = self.leader_objects_line.get()

    def _update_add_mult(self, state):
        self.model.add_mult = state
        logging.info('self.model.add_mult: {}'.format(self.model.add_mult))

    def _rig_fk_chain(self):
        builder = rig_fk_chain.RigFkChain(
            masters=self.model.leader_objects,
            root_override=self.model.root_item,
            add_mult=self.model.add_mult)
        builder.run()
