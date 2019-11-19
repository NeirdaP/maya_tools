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
            (self._update_root_item, 'root', False),
            (self._update_leader_objects, 'fk_chain', True))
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

        self.root_item_line, self.leader_objects_line = holder_widgets

        rig_ik_chain_button = sw.ExpandingButton(
            self._rig_fk_chain, sw.SmartIcon('fk_chain'))

        layout.addLayout(v_layout)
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

    def _rig_fk_chain(self):
        rig_fk_chain.rig_fk_chain(
            root=self.model.root_item,
            masters=self.model.leader_objects)
