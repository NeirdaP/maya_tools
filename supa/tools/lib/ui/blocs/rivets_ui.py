import logging
from qtpy import QtGui, QtWidgets
from ..tools import ui_tools
from supa.tools.lib.py_tools.qt import dialogs
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import rivet, riveted_controllers

reload(dialogs)
reload(selection)
reload(rivet)
reload(riveted_controllers)
reload(ui_tools)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

SPACE = ' ' * 4


class RivetsUiModel(object):
    def __init__(self):
        super(RivetsUiModel, self).__init__()
        self.edges = []
        self.item_ref_position = ''


class RivetsUi(QtWidgets.QWidget):
    def __init__(self, model=None, controller=None, parent=None):

        super(RivetsUi, self).__init__(parent=parent)

        self.model = model
        self.controller = controller

        # Rivets --------------------------------------------------------------
        rivets_layout = QtWidgets.QVBoxLayout()
        self.setLayout(rivets_layout)

        rivets_grid_layout = QtWidgets.QGridLayout()

        # Line 2 --------------------------------------------------------------
        reference_position_item_label = QtWidgets.QLabel('Ref Pos Item')
        rivets_grid_layout.addWidget(reference_position_item_label, 1, 0)

        self.ref_item_position_line = QtWidgets.QLineEdit()
        rivets_grid_layout.addWidget(self.ref_item_position_line, 1, 1)

        load_ref_item_button = QtWidgets.QPushButton('Load Item')
        load_ref_item_button.clicked.connect(
            self._load_ref_item_button_clicked)
        rivets_grid_layout.addWidget(load_ref_item_button, 1, 2)

        # Get Locator icon
        icon_path = ui_tools.get_generic_icon('rivet_icon')
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)
        # ----------------------------------------------------------------------

        # Create Rivet --------------------------------------------------------
        create_rivets_button = QtWidgets.QPushButton("Create Rivet")
        create_rivets_button.setIcon(icon)
        create_rivets_button.clicked.connect(
            self._create_rivets_button_clicked)
        # ----------------------------------------------------------------------

        # Add Cancel Null -----------------------------------------------------
        self.cancel_null_check_box = QtWidgets.QCheckBox('Add Cancel Null')
        self.cancel_null_check_box.stateChanged.connect(
            self._cancel_null_check_box_state_changed)
        # ----------------------------------------------------------------------

        # Create Riveted Controller -------------------------------------------
        self.create_riveted_controller_button = QtWidgets.QPushButton(
            "Create Riveted Controller")
        self.create_riveted_controller_button.clicked.connect(
            self._create_riveted_controller_button_clicked)
        # ----------------------------------------------------------------------

        rivets_layout.addLayout(rivets_grid_layout)
        rivets_layout.addWidget(create_rivets_button)
        rivets_layout.addWidget(self.cancel_null_check_box)
        rivets_layout.addWidget(self.create_riveted_controller_button)
        # ----------------------------------------------------------------------

        self._update_ref_item_position_line()

    def _update_ref_item_position_line(self):
        logger = logging.getLogger('_update_ref_item_position_line')
        logger.setLevel(logging.INFO)
        logger.debug(
            'Setting text to  {}'.format(self.model.item_ref_position))
        self.ref_item_position_line.setText(self.model.item_ref_position)

    def _load_ref_item_button_clicked(self):
        logger = logging.getLogger('_load_ref_item_button_clicked')
        logger.debug('Start...')
        self.model.item_ref_position = selection.get_selected_items()[0]
        self._update_ref_item_position_line()

    def _check_input_edges(self):
        self.model.edges = selection.get_selected_edges()
        message = 'Please Select 2 edges.'
        if self.model.edges:
            if len(self.model.edges) == 2:
                return True

        LOGGER.error(message)
        dialogs.ErrorDialog(message).exec_()
        return False

    def _create_rivets_button_clicked(self):
        logger = logging.getLogger('_create_rivets_button_clicked')
        logger.setLevel(logging.INFO)

        if self._check_input_edges():
            logger.debug('Creating rivet...')
            logger.debug(
                '{}self.model.edges: {}'.format(SPACE, self.model.edges))
            logger.debug(
                '{}self.model.item_ref_position: {}'
                .format(SPACE, self.model.item_ref_position))

            if not rivet.check_input():
                LOGGER.error('Please Select 2 edges.')
                return

            my_instance = dialogs.NameInputDialog(parent=self)
            if my_instance.exec_():
                name = my_instance.textValue()
                check_twist = True
                delete_tmp_curves = True
                rivet_suffix = 'rivet'
                rivet.create_rivet(
                    edges=self.model.edges,
                    transform_type=self.model.transform_type,
                    shape_type=self.model.shape_type,
                    shape_preset=self.model.shape_preset,
                    shape_direction=self.model.shape_direction,
                    item_ref_position=self.model.item_ref_position,
                    check_twist=check_twist,
                    name=name,
                    delete_tmp_curves=delete_tmp_curves,
                    rivet_suffix=rivet_suffix,
                )

    def _create_riveted_controller_button_clicked(self):
        logger = logging.getLogger('_create_riveted_controller_button_clicked')
        logger.setLevel(logging.INFO)

        if self._check_input_edges():
            logger.debug('Creating riveted controller...')
            my_instance = dialogs.NameInputDialog(parent=self)
            if my_instance.exec_():
                name = my_instance.textValue()
                riveted_controllers.create_riveted_controllers(
                    edges=self.model.edges,
                    transform_type=self.model.transform_type,
                    shape_type=self.model.shape_type,
                    shape_preset=self.model.shape_preset,
                    shape_direction=self.model.shape_direction,
                    item_ref_position=self.model.item_ref_position,
                    name=name,
                    cancel_null=self.model.cancel_null,
                )

    def _update_create_riveted_controller_button_label(self):
        logger = logging.getLogger(
            '_update_create_riveted_controller_button_label')
        logger.setLevel(logging.INFO)
        new_label = (
            "Create Riveted '{}' shaped Controller".format(
                self.model.selected_shape))
        logger.debug('new_label: {}'.format(new_label))

        # icon_path = ui_tools.get_shape_icon(self.model.selected_shape)
        icon_path = ui_tools.get_generic_icon('riveted_controller_icon')
        logger.debug('icon_path: {}'.format(icon_path))
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)

        self.create_riveted_controller_button.setText(new_label)
        self.create_riveted_controller_button.setIcon(icon)

    def _cancel_null_check_box_state_changed(self, state):
        logger = logging.getLogger('_create_riveted_controller_button_clicked')
        logger.setLevel(logging.INFO)
        self.model.cancel_null = state
        logger.debug(
            'self.model.cancel_null: {}'.format(self.model.cancel_null))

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
                callback=self._update_create_riveted_controller_button_label)
            self.model.shape_manager_ui.initialize()
