"""Rivets Ui."""
from smks_core.logging import LOGGER, SPACE
from qtpy import QtGui, QtWidgets
from smks_core.utils.python.properties import ctrl_property
from smks_core.utils.maya import selection
from smks_core.rigging import rivet
from smks_core.rigging import riveted_controllers
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt import holders
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.input_dialogs import bank
from supa import resources


# class RivetsUiModel(object):
#     """Rivets Ui Model."""
#
#     def __init__(self):
#         """Constructor."""
#         super(RivetsUiModel, self).__init__()
#         self.edges = []
#         self.item_ref_position = ''
#         self.cancel_null = 0


class RivetsWidget(QtWidgets.QWidget):
    """Rivets Ui."""

    # Read/wright properties
    # default value is defined in this class.
    edges = ctrl_property('radius', [])
    item_ref_position = ctrl_property('item_ref_position', '')
    cancel_null = ctrl_property('cancel_null', False)
    check_twist = ctrl_property('check_twist', True)
    delete_tmp_curves = ctrl_property('delete_tmp_curves', True)
    # Read only properties
    rivet_suffix = ctrl_property('rivet_suffix', 'rivet')
    transform_type = ctrl_property('transform_type')
    shape_type = ctrl_property('shape_type')
    shape_preset = ctrl_property('shape_preset')
    aim_axis = ctrl_property('aim_axis')

    @staticmethod
    def _get_icon(icon_name):
        # icon_path = ressources_manager.get_icon_path(icon_name)
        # pixmap = QtGui.QPixmap(icon_path)
        # return QtGui.QIcon(pixmap)
        return sw.SmartIcon(icon_name)

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(RivetsWidget, self).__init__(*args, **kwargs)

        self._controller = None

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        h_layout = QtWidgets.QHBoxLayout()

        check_box_layout = QtWidgets.QHBoxLayout()

        callback = self._add_ref_pos_item
        # tooltip = utils.get_tool_tip(callback)

        self.ref_item_holder = holders.SmartHolder(
            label=False,
            icon='ref_position',
            item_type='Ref Position Item',
        )

        load_ref_item_button = sw.SmartButton(callback, sw.SmartIcon(
            'ref_position'), label=False)

        check_box_layout.addWidget(load_ref_item_button)
        # check_box_layout.addWidget(self.ref_item_position_line)

        buttons_layout = QtWidgets.QGridLayout()

        # Add Cancel Null
        callback = self._add_cancel_null
        name = utils.get_nice_name(callback)
        self.cancel_null_check_box = QtWidgets.QCheckBox(name)
        self.cancel_null_check_box.setToolTip(utils.get_tool_tip(callback))
        self.cancel_null_check_box.stateChanged.connect(callback)

        h_layout.addWidget(self.ref_item_holder)
        h_layout.addWidget(self.cancel_null_check_box)
        # ----------------------------------------------------------------------

        # Buttons
        settings = (
            (self._create_rivet, 'rivet'),
            (self._create_riveted_controller, 'riveted_controller'),
        )
        buttons = []
        for column, (callback, icon_name) in enumerate(settings):
            button = sw.SmartButton(callback, sw.SmartIcon(icon_name))
            buttons_layout.addWidget(button, 1, column)
            buttons.append(button)
        # ----------------------------------------------------------------------
        create_rivets_button, self.create_riveted_controller_button = buttons

        layout.addLayout(h_layout)
        layout.addLayout(buttons_layout)
        layout.addStretch()
        self.setLayout(layout)
        # ----------------------------------------------------------------------

    @property
    def controller(self):
        return self._controller

    def _update_ref_item_position(self):
        holder_value = self.ref_item_holder.get()
        LOGGER.info('holder_value: {}'.format(holder_value))
        self.item_ref_position = holder_value

    def _add_ref_pos_item(self):
        """
        Ref Position Item.

        Load a 'reference position item' if you want to make the rivet find
        the closest possible position from it during creation.
        """
        selected_items = selection.get_selected_items()
        if selected_items:
            self.item_ref_position = selected_items[0]
        else:
            self.item_ref_position = ''
        self._update_ref_item_position_line()

    def _check_input_edges(self):
        self.edges = selection.get_selected_edges()
        message = 'Please Select 2 edges.'
        if self.edges:
            if len(self.edges) == 2:
                return True

        LOGGER.error(message)
        smart_dialogs.ErrorDialog(message).exec_()
        return False

    def _create_rivet(self):
        """Create an item that will stick between two given edges."""
        if self._check_input_edges():
            LOGGER.debug(
                '{}self.edges: {}'.format(SPACE, self.edges))
            LOGGER.debug(
                '{}self.item_ref_position: {}'
                .format(SPACE, self.item_ref_position))

            name_dialog = bank.NameInputDialog(parent=self)
            if not name_dialog.exec_():
                raise RuntimeError('Aborted by user.')

            name = name_dialog.textValue()

            LOGGER.debug('Creating rivet...')
            rivet.create_rivet(
                edges=self.edges,
                transform_type=self.transform_type,
                shape_type=self.shape_type,
                shape_preset=self.shape_preset,
                shape_direction=self.aim_axis,
                item_ref_position=self.item_ref_position,
                check_twist=self.check_twist,
                name=name,
                delete_tmp_curves=self.delete_tmp_curves,
                rivet_suffix=self.rivet_suffix,
            )

    def _create_riveted_controller(self):
        """
        Riveted Controller.

        Create a simple hierarchy (with an optionnal cancel null) that will
        stick between two given edges.
        """
        if self._check_input_edges():
            LOGGER.debug('Creating riveted controller...')
            my_instance = bank.NameInputDialog(parent=self)
            if my_instance.exec_():
                name = my_instance.textValue()
                riveted_controllers.create_riveted_controllers(
                    edges=self.edges,
                    transform_type=self.transform_type,
                    shape_type=self.shape_type,
                    shape_preset=self.shape_preset,
                    shape_direction=self.aim_axis,
                    item_ref_position=self.ref_item_holder.get(),
                    name=name,
                    cancel_null=self.cancel_null,
                )

    def _add_cancel_null(self, state):
        """
        Cancel  Null.

        Check if you want a null with negated translations to be added
        during the riveted controller's creation
        """
        self.cancel_null = state
        LOGGER.debug('self.cancel_null: {}'.format(self.cancel_null))

    def _update_create_riveted_controller_button_label(self):
        new_label = ("Create Riveted '{}' shaped Controller".format(
            self.selected_shape))
        LOGGER.debug('new_label: {}'.format(new_label))

        icon_path = resources.get_icon_path_from_name('riveted_controller_icon')
        LOGGER.debug('icon_path: {}'.format(icon_path))
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)

        self.create_riveted_controller_button.setText(new_label)
        self.create_riveted_controller_button.setIcon(icon)

    def set_controller(self, controller):
        self._controller = controller
        self.ref_item_holder.subscribe(self._update_ref_item_position)
        self.cancel_null_check_box.setChecked(self.cancel_null)
        self.ref_item_holder.set(self.item_ref_position)
