import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.maya import selection, display
from supa.tools.lib.py_tools.rigging import lib, rig_tools

reload(ressources_manager)
reload(selection)
reload(display)
reload(lib)
reload(rig_tools)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class RigSelectedUi(QtWidgets.QWidget):
    def __init__(
            self, model=None, controller=None, parent=None):

        super(RigSelectedUi, self).__init__(parent=parent)
        self.model = model
        self.controller = controller

        layout = QtWidgets.QVBoxLayout()

        rig_mode_layout = QtWidgets.QHBoxLayout()
        rig_mode_label = QtWidgets.QLabel('Rig Mode')

        self.rig_mode_combo_box = QtWidgets.QComboBox()
        self.rig_mode_combo_box.addItems(lib.RIG_MODES)
        if self.model.rig_mode:
            self.rig_mode_combo_box.setCurrentIndex(
                lib.RIG_MODES.index(self.model.rig_mode))
        self.rig_mode_combo_box.currentIndexChanged.connect(
            self._rig_mode_combo_box_index_changed)

        rig_mode_layout.addWidget(rig_mode_label)
        rig_mode_layout.addWidget(self.rig_mode_combo_box)
        rig_mode_layout.addStretch()

        layout.addLayout(rig_mode_layout)

        self.rig_selected_transforms_button = QtWidgets.QPushButton(
            'Rig Selected Transforms')
        self.rig_selected_transforms_button.clicked.connect(
            self._rig_selected_transforms_button_clicked)

        layout.addWidget(self.rig_selected_transforms_button)

        self.setLayout(layout)

    def _rig_mode_combo_box_index_changed(self, index):
        logger = logging.getLogger(
            '_rig_mode_combo_box_index_changed')
        logger.setLevel(logging.DEBUG)
        self.model.rig_mode = lib.RIG_MODES[index]
        logger.debug('self.model.rig_mode: {}'.format(self.model.rig_mode))

    def _update_rig_selected_transforms_button_label(self, message=None):
        logger = logging.getLogger(
            '_update_rig_selected_transforms_button_label')
        logger.setLevel(logging.DEBUG)

        if message:
            logger.info(message)
        icon_path = ressources_manager.get_icon_path(self.model.selected_shape)
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)
        buttons = (
            # (self.create_placed_item_button, ''),
            (self.rig_selected_transforms_button, 's'),)
        for button, plural in buttons:
            button.setText(
                "Add '{}' shaped Controllers".format(
                    self.model.selected_shape, plural))
            button.setIcon(icon)

    def _rig_selected_transforms_button_clicked(self):
        logger = logging.getLogger('_rig_selected_transforms_button_clicked')
        logger.setLevel(logging.DEBUG)
        logger.debug('Adding controllers...')
        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            LOGGER.error('Please select transforms first.')
            return False

        controllers = rig_tools.rig_items(
            selected_transforms,
            shape_type=self.model.selected_shape,
            add_nulls=True,
            base_name=self.model.base_name,
            direction=self.model.shape_direction,
            scale=(1, 1, 1),
            rig_mode=self.model.rig_mode)
        if controllers:
            if self.model.auto_color:
                LOGGER.info('Applying auto_color ...')
                display.set_auto_color(controllers)
            return True

    def set_a_shape_manager_ui(self):
        logger = logging.getLogger('set_a_shape_manager_ui')
        logger.setLevel(logging.INFO)

        if self.model.item_type_ui:
            logger.debug(
                'self.model.item_type_ui: {}'.format(self.model.item_type_ui))
            logger.debug(
                'Asking controller {} to register'.format(self.controller))

            self.controller.register(
                publisher=self.model.shape_manager_ui,
                subscriber=self,
                event='Shape Type Changed',
                callback=self._update_rig_selected_transforms_button_label)
            self.model.shape_manager_ui.initialize()
