import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt.tools import utils
from supa.tools.lib.py_tools.qt.templates import dialogs, smart_widgets as sw
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import rivet, riveted_controllers

reload(ressources_manager)
reload(utils)
reload(sw)
reload(dialogs)
reload(selection)
reload(rivet)
reload(riveted_controllers)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

SPACE = ' ' * 4


class RivetsUiModel(object):
    def __init__(self):
        super(RivetsUiModel, self).__init__()
        self.edges = []
        self.item_ref_position = ''
        self.cancel_null = 0


class RivetsUi(QtWidgets.QWidget):
    '''
        Rivets
    '''
    @staticmethod
    def _get_icon(icon_name):
        icon_path = ressources_manager.get_icon_path(icon_name)
        pixmap = QtGui.QPixmap(icon_path)
        return QtGui.QIcon(pixmap)

    def __init__(self, model=None, controller=None, parent=None):

        super(RivetsUi, self).__init__(parent=parent)

        self.model = model
        self.controller = controller

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        check_box_layout = QtWidgets.QHBoxLayout()

        callback = self._add_ref_pos_item
        tooltip = utils.get_tool_tip(callback)

        self.ref_item_position_line = QtWidgets.QLineEdit()
        self.ref_item_position_line.setToolTip(tooltip)

        load_ref_item_button = sw.SmartButton(callback, sw.SmartIcon(
            'ref_position'), label=False)
        # name = utils.get_nice_name(callback)
        # load_ref_item_button = QtWidgets.QPushButton(name)
        # load_ref_item_button.clicked.connect(callback)
        # load_ref_item_button.setToolTip(tooltip)

        check_box_layout.addWidget(load_ref_item_button)
        check_box_layout.addWidget(self.ref_item_position_line)

        buttons_layout = QtWidgets.QGridLayout()

        # Add Cancel Null
        cancel_null_layout = QtWidgets.QHBoxLayout()
        callback = self._add_cancel_null
        name = utils.get_nice_name(callback)
        self.cancel_null_check_box = QtWidgets.QCheckBox(name)
        self.cancel_null_check_box.setChecked(self.model.cancel_null)
        self.cancel_null_check_box.setToolTip(utils.get_tool_tip(callback))
        self.cancel_null_check_box.stateChanged.connect(callback)

        empty_space_layout = QtWidgets.QHBoxLayout()
        empty_space_layout.addStretch()
        buttons_layout.addLayout(empty_space_layout, 0, 0)
        cancel_null_layout.addStretch()
        cancel_null_layout.addWidget(self.cancel_null_check_box, 0, 1)
        cancel_null_layout.addStretch()
        buttons_layout.addLayout(cancel_null_layout, 0, 1)
        # ----------------------------------------------------------------------

        # Buttons
        settings = (
            (self._create_rivet, 'rivet'),
            (self._create_riveted_controller, 'riveted_controller'),
        )
        buttons = []
        for column, (callback, icon_name) in enumerate(settings):
            # icon = self._get_icon(icon_name)
            # name = utils.get_nice_name(callback)
            # button = QtWidgets.QPushButton(icon, name)
            # button.clicked.connect(callback)
            # button.setToolTip(utils.get_tool_tip(callback))
            button = sw.SmartButton(callback, sw.SmartIcon(icon_name))
            buttons_layout.addWidget(button, 1, column)
            buttons.append(button)
        # ----------------------------------------------------------------------
        create_rivets_button, self.create_riveted_controller_button = buttons

        layout.addLayout(check_box_layout)
        # layout.addLayout(cancel_null_layout)
        layout.addLayout(buttons_layout)
        layout.addStretch()
        self.setLayout(layout)
        # ----------------------------------------------------------------------

        self._update_ref_item_position_line()

    def _update_ref_item_position_line(self):
        logger = logging.getLogger('_update_ref_item_position_line')
        logger.setLevel(logging.INFO)
        logger.debug(
            'Setting text to  {}'.format(self.model.item_ref_position))
        self.ref_item_position_line.setText(self.model.item_ref_position)

    def _add_ref_pos_item(self):
        '''
            Load a 'reference position item' if you want to make the rivet find
             the closest possible position from it during creation.
        '''
        selected_items = selection.get_selected_items()
        if selected_items:
            self.model.item_ref_position = selected_items[0]
        else:
            self.model.item_ref_position = ''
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

    def _create_rivet(self):
        '''
            Create an item that will stick between two given edges
        '''
        logger = logging.getLogger('_create_rivet')
        logger.setLevel(logging.INFO)

        if self._check_input_edges():
            logger.debug(
                '{}self.model.edges: {}'.format(SPACE, self.model.edges))
            logger.debug(
                '{}self.model.item_ref_position: {}'
                .format(SPACE, self.model.item_ref_position))

            my_instance = dialogs.NameInputDialog(parent=self)
            if my_instance.exec_():
                name = my_instance.textValue()
                check_twist = True
                delete_tmp_curves = True
                rivet_suffix = 'rivet'

                logger.debug('Creating rivet...')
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

    def _create_riveted_controller(self):
        '''
            Create a simple hierarchy (with an optionnal cancel null) that will
             stick between two given edges
        '''
        logger = logging.getLogger('_create_riveted_controller')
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

    def _add_cancel_null(self, state):
        '''
            Check if you want a null with negated translations to be added
            during the riveted controller's creation
        '''
        logger = logging.getLogger('_add_cancel_null')
        logger.setLevel(logging.DEBUG)
        self.model.cancel_null = state
        logger.debug(
            'self.model.cancel_null: {}'.format(self.model.cancel_null))

    def _update_create_riveted_controller_button_label(self):
        logger = logging.getLogger(
            '_update_create_riveted_controller_button_label')
        logger.setLevel(logging.INFO)
        new_label = (
            "Create Riveted '{}' shaped Controller".format(
                self.model.selected_shape))
        logger.debug('new_label: {}'.format(new_label))

        # icon_path = ressources_manager.get_icon_path(self.model.selected_shape)
        icon_path = ressources_manager.get_icon_path('riveted_controller_icon')
        logger.debug('icon_path: {}'.format(icon_path))
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)

        self.create_riveted_controller_button.setText(new_label)
        self.create_riveted_controller_button.setIcon(icon)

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
