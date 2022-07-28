"""Generate From Ffd Ui."""
from smks_core.logging import LOGGER, Indent
from smks_core.utils.python.properties import ctrl_property
from qtpy import QtWidgets
from smks_core.utils.maya import display, deformers, selection
from smks_core.rigging import rig_ffd
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import combo_boxes
from supa.lib.py_tools.qt.input_dialogs import bank
from supa.lib.py_tools.qt import smart_widgets as sw


class GenerateItemsFromFfdUi(QtWidgets.QWidget):
    """Rig Ffd."""
    #  ____                _                   _
    # |  _ \ ___  __ _  __| |       ___  _ __ | |_   _
    # | |_) / _ \/ _` |/ _` |_____ / _ \| '_ \| | | | |
    # |  _ <  __/ (_| | (_| |_____| (_) | | | | | |_| |
    # |_| \_\___|\__,_|\__,_|      \___/|_| |_|_|\__, |
    #                                            |___/
    default_add_nulls_state = ctrl_property('default_add_nulls_state')
    default_auto_skin_state = ctrl_property('default_auto_skin_state')
    default_auto_rig_state = ctrl_property('default_auto_rig_state')
    shape_preset = ctrl_property('shape_preset')
    auto_color = ctrl_property('auto_color')
    rig_mode = ctrl_property('rig_mode')

    def __init__(self, controller, *args, **kwargs):
        """Generate From Ffd Main Class."""
        super(GenerateItemsFromFfdUi, self).__init__(*args, **kwargs)
        self.controller = controller
        self.model = self.controller.model

        axis_tooltip = (
            'Local Axis of the Lattice transform that points from the wanted '
            'Left Side, to the wanted Right Side.')

        layout = QtWidgets.QVBoxLayout()

        label_layout = QtWidgets.QHBoxLayout()

        label = QtWidgets.QLabel('Lattice Local Right -> Left Axis')
        label.setMaximumWidth(180)
        label.setToolTip(axis_tooltip)

        self.axis_combo_box = combo_boxes.AxisComboBox()
        self.axis_combo_box.setToolTip(axis_tooltip)

        label_layout.addWidget(label)
        label_layout.addWidget(self.axis_combo_box)

        options_layout = QtWidgets.QHBoxLayout()

        settings = (
            ('Add Nulls', self._add_nulls_state_changed,
             self.default_add_nulls_state),
            ('Auto Skin', self._auto_skin_state_changed,
             self.default_auto_skin_state),
            ('Auto Rig', self._auto_rig_state_changed,
             self.default_auto_rig_state)
        )
        check_boxes = []
        for label, callback, model_var in settings:
            cb_layout = QtWidgets.QHBoxLayout()
            check_box = QtWidgets.QCheckBox()
            check_box.setChecked(model_var)
            check_box.stateChanged.connect(callback)
            q_label = QtWidgets.QLabel(label)
            cb_layout.addWidget(check_box)
            cb_layout.addWidget(q_label)
            cb_layout.addStretch()

            options_layout.addLayout(cb_layout)
            check_boxes.append(check_box)
        self.add_nulls_check_box = check_boxes[0]
        self.auto_skin_check_box = check_boxes[1]
        self.auto_rig_check_box = check_boxes[2]

        layout.addLayout(label_layout)
        layout.addLayout(options_layout)

        # Run Button ##########################################################
        # button = QtWidgets.QPushButton('Generate Items From Ffd !')

        for callback in (self._generate_items_from_ffd, self._mirror_ffd):
            layout.addWidget(
                sw.SmartButton(callback, icon=sw.SmartIcon('ffd')))
        # button.setMinimumWidth(200)
        # button.clicked.connect(self.button_pushed)
        # button.setStyleSheet("QPushButton {background-color: green;}")
        # ######################################################################

        layout.addStretch()

        self.setLayout(layout)

    @property
    def selected_ffd(self):
        # selected_ffd = selection.get_selected_items_of_type('lattice')
        selected_ffd = selection.get_selected_items_of_shape_type('lattice')
        if selected_ffd:
            if len(selected_ffd) > 1:
                display.message('Using only the last selected ffd')
            return selected_ffd[-1]
        else:
            raise RuntimeError('Please select a ffd first.')

    @property
    def add_nulls(self):
        return self.add_nulls_check_box.isChecked()

    @property
    def auto_skin(self):
        return self.auto_skin_check_box.isChecked()

    @property
    def auto_rig(self):
        return self.auto_rig_check_box.isChecked()

    @property
    def axis(self):
        return self.axis_combo_box.get_axis_vec()

    # @property
    # def rig_mode(self):
        # return self.controller.rig_mode

    def _add_nulls_state_changed(self, state):
        self.controller.add_nulls = state
        LOGGER.debug('self.controller.add_nulls: {}'.format(self.controller.add_nulls))

    def _auto_skin_state_changed(self, state):
        self.controller.auto_skin = state
        LOGGER.debug('self.controller.auto_skin: {}'.format(self.controller.auto_skin))

    def _auto_rig_state_changed(self, state):
        self.controller.auto_rig = state
        LOGGER.debug('self.controller.auto_rig: {}'.format(self.controller.auto_rig))

    # def _get_selected_ffd(self):
    #     selected_ffd = selection.get_selected_items_of_type('lattice')
    #     if selected_ffd:
    #         return selected_ffd[-1]
    #     else:
    #         return ''

    def _query_base_name(self, pre_filled_base_name=''):
        my_instance = bank.NameInputDialog(
            pre_filled_base_name, parent=self)
        if my_instance.exec_():
            return my_instance.textValue()
        else:
            raise RuntimeError('Cancelled by user.')

    @decorators.notify_user
    def _generate_items_from_ffd(self, indent=0):
        """Generate Items From Ffd."""
        ind = Indent(indent)

        pre_filled_base_name = self.selected_ffd.shortName(stripNamespace=True)
        base_name = self._query_base_name(pre_filled_base_name)

        LOGGER.debug('{}self.selected_ffd: {}'.format(
            ind.nt(1), self.selected_ffd))
        LOGGER.debug('{}self.axis: {}'.format(ind.nt(1), self.axis))
        LOGGER.debug('{}self.shape_preset: {}'.format(
            ind.nt(1), self.shape_preset))
        LOGGER.debug('{}self.add_nulls: {}'.format(ind.nt(1), self.add_nulls))
        LOGGER.debug('{}self.auto_skin: {}'.format(ind.nt(1), self.auto_skin))
        LOGGER.debug('{}self.auto_rig: {}'.format(ind.nt(1), self.auto_rig))
        LOGGER.debug('{}self.auto_color: {}'.format(
            ind.nt(1), self.auto_color))
        LOGGER.debug('{}self.rig_mode: {}'.format(ind.nt(1), self.rig_mode))
        LOGGER.debug('{}base_name: {}'.format(ind.nt(1), base_name))

        created_items = rig_ffd.rig_ffd(
            self.selected_ffd,
            axis=self.axis_combo_box.get_axis_vec(),
            shape_aspect=self.shape_preset,
            add_nulls=self.add_nulls,
            auto_skin=self.auto_skin,
            auto_rig=self.auto_rig,
            auto_color=self.auto_color,
            rig_mode=self.rig_mode,
            base_name=base_name)
        if not created_items:
            raise RuntimeError('No items created during rig_ffd!')

    def _mirror_ffd(self):
        lattices = selection.get_selected_items_of_type('lattice')
        if lattices:
            if not len(lattices) > 1:
                LOGGER.error("Please select at least 2 lattices")
                return False

            source_lattice = lattices[0]
            for dest_lattice in lattices[1:]:
                deformers.MirrorFfd(
                    source_lattice, dest_lattice,
                    mirror_axis=self.axis_combo_box.get_axis_vec())
