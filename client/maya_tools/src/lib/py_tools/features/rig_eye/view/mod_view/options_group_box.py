from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QGroupBox, QLabel, QVBoxLayout, QGridLayout,
                            QHBoxLayout)

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python.properties import ctrl_property

from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.combo_boxes.naming_convention_combo_box import (
    NamingConventionComboBox)
from smks_core.src.qt.widgets.combo_boxes.sides_combo_box import SidesComboBox


class OptionsGroupBox(QGroupBox):
    def __init__(self, *args, **kwargs):
        super().__init__('Create options', *args, **kwargs)
        self._controller = None
        self._naming_convention_controller = None
        self._maya_controller = None

        self.setLayout(QVBoxLayout())

        # Grid Layout ---------------------------------------------------------
        grid_layout = QGridLayout()

        settings = (['Side', SidesComboBox],
                    ['Naming Convention', NamingConventionComboBox])
        cbs = []
        for col, (name, cb) in enumerate(settings):
            label = QLabel(name)
            label.setAlignment(Qt.AlignCenter)
            grid_layout.addWidget(label, col, 0)
            cb = cb()
            grid_layout.addWidget(cb, col, 1)
            cbs.append(cb)
        self.side_cb, self.naming_cb = cbs
        # ---------------------------------------------------------------------

        # Center Tip Layout ---------------------------------------------------
        self.center_tip_group = QGroupBox(
            'Specify Eye center and tip (optional)')
        self.center_tip_group.setCheckable(True)
        self.center_tip_group.setChecked(False)
        self.center_tip_group.setLayout(QVBoxLayout())

        h_layout = QHBoxLayout()
        self.center_field = ItemInputWidget(icon='eye_center', label=None,
                                            transform_type='Eye Center transform')
        self.tip_field = ItemInputWidget(icon='eye_tip', label=None,
                                         transform_type='Eye Tip transform')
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
    def maya_controller(self):
        return self.controller.maya_facade

    @property
    def naming_convention_controller(self):
        return self.controller.naming_convention_controller

    @property
    def center(self):
        LOGGER.debug(f'Returning self.tip_field.get(): '
                     f'{self.center_field.get()}')
        return self.center_field.get()

    @property
    def tip(self):
        LOGGER.debug(f'Returning self.tip_field.get(): {self.tip_field.get()}')
        return self.tip_field.get()

    @property
    def ui_side(self):
        return self.naming_convention_controller.ui_side

    @ui_side.setter
    def ui_side(self, side):
        self.naming_convention_controller.ui_side = side

    @property
    def ui_naming_convention(self):
        return self.naming_convention_controller.ui_naming_convention

    @ui_naming_convention.setter
    def ui_naming_convention(self, naming_convention):
        self.naming_convention_controller.ui_naming_convention = \
            naming_convention

    @property
    def ui_naming_convention_name(self):
        return self.naming_convention_controller.ui_naming_convention_name

    @ui_naming_convention_name.setter
    def ui_naming_convention_name(self, naming_convention_name):
        self.naming_convention_controller.ui_naming_convention_name = \
            naming_convention_name

    selected_transforms = ctrl_property('selected_transforms')

    # @property
    # def selected_transforms(self):
    #     return selection.get_selected_transforms()

    def _update_naming_convention(self, naming_convention_name: str):
        """
        Update controller's naming_convention name
        Args:
            naming_convention_name:
        """
        self.controller.set_naming_convention_name(naming_convention_name)
        LOGGER.info(f'self.ui_naming_convention_name : '
                    f'{self.ui_naming_convention_name}')
        LOGGER.info(f'self.ui_naming_convention : {self.ui_naming_convention}')

    def _update_side(self, side: str):
        """
        Updated controller's side
        Args:
            side:
        """
        LOGGER.info(f'side : {side}')
        self.ui_side = None if side == 'None' else side
        LOGGER.info(f'self.side : {self.ui_side}')

    def set_controller(self, controller):
        self._controller = controller
        self.side_cb.setCurrentText(self.ui_side)
        LOGGER.info(f'self.ui_naming_convention_name: '
                    f'{self.ui_naming_convention_name}')
        LOGGER.info(f'self.ui_naming_convention: {self.ui_naming_convention}')
        self.naming_cb.setCurrentText(self.ui_naming_convention_name)
        # self.center_tip_group.toggled.connect(self.controller.set_items)
        self.naming_cb.currentIndexChanged[str].connect(
            self._update_naming_convention)
        self.side_cb.currentIndexChanged[str].connect(self._update_side)

    def set_items(self):
        self.center_field.set(self.center_item)
        self.tip_field.set(self.tip_item)
