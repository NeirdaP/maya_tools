"""Generate From Ffd Ui."""
from smks_core.logging import LOGGER
from smks_core.utils.python.properties import ctrl_property
from qtpy import QtWidgets
from smks_core.utils.maya import display, selection
from supa.lib.py_tools.qt import combo_boxes
from supa.lib.py_tools.qt.input_dialogs import bank
from supa.lib.py_tools.qt import smart_widgets as sw


class GenerateItemsFromFfdWidget(QtWidgets.QWidget):
    """Rig Ffd."""
    #  ____                _                   _
    # |  _ \ ___  __ _  __| |       ___  _ __ | |_   _
    # | |_) / _ \/ _` |/ _` |_____ / _ \| '_ \| | | | |
    # |  _ <  __/ (_| | (_| |_____| (_) | | | | | |_| |
    # |_| \_\___|\__,_|\__,_|      \___/|_| |_|_|\__, |
    #                                            |___/
    add_nulls = ctrl_property('add_nulls')
    auto_rig = ctrl_property('auto_rig')
    rig_mode = ctrl_property('rig_mode')
    shape_preset = ctrl_property('shape_preset')
    auto_color = ctrl_property('auto_color')

    auto_skin = ctrl_property('auto_skin', True)

    def __init__(self,  *args, **kwargs):
        """Generate From Ffd Main Class."""
        super(GenerateItemsFromFfdWidget, self).__init__(*args, **kwargs)
        self._controller = None

        axis_tooltip = (
            'Local Axis of the Lattice transform that points from the wanted '
            'Left Side, to the wanted Right Side.')

        self.setLayout(QtWidgets.QVBoxLayout())

        label_layout = QtWidgets.QHBoxLayout()

        label = QtWidgets.QLabel('Lattice Local Right -> Left Axis')
        label.setMaximumWidth(180)
        label.setToolTip(axis_tooltip)

        self.axis_combo_box = combo_boxes.AxisComboBox()
        self.axis_combo_box.setToolTip(axis_tooltip)

        label_layout.addWidget(label)
        label_layout.addWidget(self.axis_combo_box)

        options_layout = QtWidgets.QHBoxLayout()

        # settings = (
        #     ('Add Nulls', self._add_nulls_state_changed,
        #      self.default_add_nulls_state),
        #     ('Auto Skin', self._auto_skin_state_changed,
        #      self.default_auto_skin_state),
        #     ('Auto Rig', self._auto_rig_state_changed,
        #      self.default_auto_rig_state)
        # )
        # check_boxes = []
        # for label, callback, model_var in settings:

        cb_layout = QtWidgets.QHBoxLayout()
        self.auto_skin_check_box = QtWidgets.QCheckBox('Auto skin')
        # self.auto_skin_check_box.setChecked(self.auto_skin)

        q_label = QtWidgets.QLabel(label)
        cb_layout.addWidget(self.auto_skin_check_box)
        cb_layout.addWidget(q_label)
        cb_layout.addStretch()

        options_layout.addLayout(cb_layout)

        # self.add_nulls_check_box = check_boxes[0]
        #  = check_boxes[1]
        # self.auto_rig_check_box = check_boxes[2]

        self.layout().addLayout(label_layout)
        self.layout().addLayout(options_layout)

        # Run Button ##########################################################
        # button = QtWidgets.QPushButton('Generate Items From Ffd !')

        self.generate_items_from_ffd_btn = sw.SmartButton(icon=sw.SmartIcon(
            'ffd'))
        self.mirror_ffd_btn = sw.SmartButton(icon=sw.SmartIcon(
            'ffd'))

        self.layout().addWidget(self.generate_items_from_ffd_btn)
        self.layout().addWidget(self.mirror_ffd_btn)
        # button.setMinimumWidth(200)
        # button.clicked.connect(self.button_pushed)
        # button.setStyleSheet("QPushButton {background-color: green;}")
        # ######################################################################

        self.layout().addStretch()

    # @property
    # def add_nulls(self):
    #     return self.add_nulls_check_box.isChecked()
    #
    # @property
    # def auto_skin(self):
    #     return self.auto_skin_check_box.isChecked()
    #
    # @property
    # def auto_rig(self):
    #     return self.auto_rig_check_box.isChecked()

    @property
    def controller(self):
        return self._controller

    @property
    def axis(self):
        return self.axis_combo_box.get_axis_vec()

    # @property
    # def rig_mode(self):
        # return self.controller.rig_mode

    # def _add_nulls_state_changed(self, state):
    #     self.controller.add_nulls = state
    #     LOGGER.debug('self.controller.add_nulls: {}'.format(self.controller.add_nulls))
    #
    # def _auto_skin_state_changed(self, state):
    #     self.controller.auto_skin = state
    #     LOGGER.debug('self.controller.auto_skin: {}'.format(self.controller.auto_skin))
    #
    # def _auto_rig_state_changed(self, state):
    #     self.controller.auto_rig = state
    #     LOGGER.debug('self.controller.auto_rig: {}'.format(self.controller.auto_rig))

    # def _get_selected_ffd(self):
    #     selected_ffd = selection.get_selected_items_of_type('lattice')
    #     if selected_ffd:
    #         return selected_ffd[-1]
    #     else:
    #         return ''

    # def _query_base_name(self, pre_filled_base_name=''):
    #     my_instance = bank.NameInputDialog(
    #         pre_filled_base_name, parent=self)
    #     if my_instance.exec_():
    #         return my_instance.textValue()
    #     else:
    #         raise RuntimeError('Cancelled by user.')

    def _set_auto_skin(self, state):
        self.auto_skin_check_box.setChecked(state)

    def set_controller(self, controller):
        self._controller = controller

        self.auto_skin_check_box.setChecked(self.auto_skin)
        self.auto_skin_check_box.stateChanged.connect(self._set_auto_skin)

        self.generate_items_from_ffd_btn.subscribe(
            self.controller.generate_items_from_ffd)
        self.mirror_ffd_btn.subscribe(self.controller.mirror_ffd)
