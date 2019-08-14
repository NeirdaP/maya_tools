import logging
from qtpy import QtCore, QtGui, QtWidgets
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.maya import selection, display
from supa.tools.lib.py_tools.rigging import lib, rig_tools
from supa.tools.lib.py_tools.qt import smart_widgets as sw

reload(ressources_manager)
reload(selection)
reload(display)
reload(lib)
reload(rig_tools)
reload(sw)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class RigSelectedUiModel(object):
    def __init__(self):
        super(RigSelectedUiModel, self).__init__()
        # self.rig_mode = lib.RIG_MODES[0]
        self.auto_color =  True


class RigSelectedUi(QtWidgets.QWidget):
    '''Rig Selected Items'''
    def __init__(
            self, model=None, controller=None, parent=None):

        super(RigSelectedUi, self).__init__(parent=parent)
        self.model = model
        self.controller = controller

        layout = QtWidgets.QVBoxLayout()

        # rig_mode_layout = QtWidgets.QHBoxLayout()
        # rig_mode_sub_layout = QtWidgets.QVBoxLayout()
        # rig_mode_label = QtWidgets.QLabel('Rig Mode')
        # rig_mode_label.setAlignment(QtCore.Qt.AlignCenter)

        # self.rig_mode_combo_box = QtWidgets.QComboBox()
        # self.rig_mode_combo_box.addItems(lib.RIG_MODES)
        # if self.model.rig_mode:
        #     self.rig_mode_combo_box.setCurrentIndex(
        #         lib.RIG_MODES.index(self.model.rig_mode))
        # self.rig_mode_combo_box.currentIndexChanged.connect(
        #     self._rig_mode_combo_box_index_changed)

        # rig_mode_sub_layout.addWidget(rig_mode_label)
        # rig_mode_sub_layout.addWidget(self.rig_mode_combo_box)

        # rig_mode_layout.addStretch()
        # rig_mode_layout.addLayout(rig_mode_sub_layout)
        # rig_mode_layout.addStretch()

        # layout.addLayout(rig_mode_layout)

        self.rig_selected_transforms_button = sw.SmartButton(
            self._rig_selected_transforms, sw.SmartIcon('rig'))
        # self.rig_selected_transforms_button = QtWidgets.QPushButton(
        #     'Rig Selected Transforms')
        # self.rig_selected_transforms_button.clicked.connect(
        #     self._rig_selected_transforms)

        layout.addWidget(self.rig_selected_transforms_button)
        layout.addStretch()

        self.setLayout(layout)

    # def _rig_mode_combo_box_index_changed(self, index):
    #     self.model.rig_mode = lib.RIG_MODES[index]
    #     logging.debug('self.model.rig_mode: {}'.format(self.model.rig_mode))

    def _update_rig_selected_transforms_button_label(self, message=None):
        if message:
            logging.info(message)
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

    def _rig_selected_transforms(self):
        '''Rig Select transforms'''

        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            LOGGER.error('Please select transforms first.')
            return False

        logging.debug(
            'Rigging {} Selected transforms...'.format(
                len(selected_transforms)))

        controllers = rig_tools.rig_items(
            selected_transforms,
            shape_preset=self.model.shape_preset,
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
        if self.model.item_type_ui:
            logging.debug(
                'self.model.item_type_ui: {}'.format(self.model.item_type_ui))
            logging.debug(
                'Asking controller {} to register'.format(self.controller))

            self.controller.register(
                publisher=self.model.shape_manager_ui,
                subscriber=self,
                event='Shape Type Changed',
                callback=self._update_rig_selected_transforms_button_label)
            self.model.shape_manager_ui.initialize()
