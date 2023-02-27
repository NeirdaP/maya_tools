from smks_core.logging import LOGGER
from qtpy import QtCore, QtWidgets
from supa.lib.py_tools.qt import combo_boxes
from supa.lib.py_tools.qt import holders
from smks_core.utils.python.properties import ctrl_property


class OptionsGroupBox(QtWidgets.QGroupBox):
    def __init__(self, *args, **kwargs):
        super(OptionsGroupBox, self).__init__('Create options', *args, **kwargs)
        self._controller = None

        self.setLayout(QtWidgets.QVBoxLayout())

        # Grid Layout ---------------------------------------------------------
        grid_layout = QtWidgets.QGridLayout()

        settings = (
            ['Side', combo_boxes.SidesComboBox],
            ['Naming Convention', combo_boxes.NamingConventionComboBox],
        )
        cbs = []
        for col, (name, cb) in enumerate(settings):
            label = QtWidgets.QLabel(name)
            label.setAlignment(QtCore.Qt.AlignCenter)
            grid_layout.addWidget(label, col, 0)
            cb = cb()
            grid_layout.addWidget(cb, col, 1)
            cbs.append(cb)
        self.side_cb, self.naming_cb = cbs
        # ---------------------------------------------------------------------

        # Center Tip Layout ---------------------------------------------------
        self.center_tip_group = QtWidgets.QGroupBox(
            'Specify Eye center and tip (optionnal)')
        self.center_tip_group.setCheckable(True)
        self.center_tip_group.setChecked(False)
        self.center_tip_group.setLayout(QtWidgets.QVBoxLayout())

        h_layout = QtWidgets.QHBoxLayout()
        self.center_field = holders.SmartHolder(
            icon='eye_center', label=None,
            item_type='Eye Center transform')
        self.tip_field = holders.SmartHolder(
            icon='eye_tip', label=None, item_type='Eye Tip transform')
        h_layout.addWidget(self.center_field)
        h_layout.addWidget(self.tip_field)
        self.center_tip_group.layout().addLayout(h_layout)

        self.layout().addLayout(grid_layout)
        # self.layout().addWidget(self.center_tip_group)
        # ---------------------------------------------------------------------

    @property
    def controller(self):
        return self._controller

    @property
    def center(self):
        LOGGER.debug('Returning self.tip_field.get(): {}'.format(
            self.center_field.get()))
        return self.center_field.get()

    @property
    def tip(self):
        LOGGER.debug('Returning self.tip_field.get(): {}'.format(
            self.tip_field.get()))
        return self.tip_field.get()

    # @property
    # def naming_convention(self):
    #     LOGGER.debug('returning self.naming_cb.get(): {}'.format(
    #         self.naming_cb.get()))
    #     return self.naming_cb.get()
    ui_naming_convention = ctrl_property('ui_naming_convention')
    ui_naming_convention_name = ctrl_property('ui_naming_convention_name')

    # @property
    # def side(self):
    #     return self.side_cb.get()
    ui_side = ctrl_property('ui_side')

    selected_transforms = ctrl_property('selected_transforms')

    # @property
    # def selected_transforms(self):
    #     return selection.get_selected_transforms()

    def _update_naming_convention(self, naming_convention_name):
        """
        Update controller's naming_convention name
        :param naming_convention_name: naming convention name
        :type naming_convention_name: str
        :return:
        :rtype:
        """
        self.controller.set_naming_convention_name(naming_convention_name)
        LOGGER.info('self.ui_naming_convention_name : {}'.format(
            self.ui_naming_convention_name))
        LOGGER.info('self.ui_naming_convention : {}'.format(
            self.ui_naming_convention))

    def _update_side(self, side):
        """
        Updated controller's side
        :param side:
        :type side:
        :return:
        :rtype:
        """
        LOGGER.info('side : {}'.format(side))
        self.ui_side = None if side == 'None' else side
        LOGGER.info('self.side : {}'.format(self.ui_side))

    def set_controller(self, controller):
        self._controller = controller
        self.side_cb.setCurrentText(self.ui_side)
        LOGGER.info('self.ui_naming_convention_name: {}'.format(
            self.ui_naming_convention_name))
        LOGGER.info('self.ui_naming_convention: {}'.format(
            self.ui_naming_convention))
        self.naming_cb.setCurrentText(self.ui_naming_convention_name)
        # self.center_tip_group.toggled.connect(self.controller.set_items)
        self.naming_cb.currentIndexChanged[str].connect(
            self._update_naming_convention)
        self.side_cb.currentIndexChanged[str].connect(self._update_side)

    def set_items(self):
        self.center_field.set(self.center_item)
        self.tip_field.set(self.tip_item)
