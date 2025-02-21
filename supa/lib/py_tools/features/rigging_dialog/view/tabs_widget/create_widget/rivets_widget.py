"""Rivets Ui."""

from qtpy.QtWidgets import QVBoxLayout, QHBoxLayout, QGridLayout
from qtpy import QtGui, QtWidgets

from smks_core.src.logging import LOGGER, SPACE
from smks_core.src.maya.rigging.rivet import create_rivet
from smks_core.src.maya.rigging.riveted_controllers import \
    create_riveted_controllers

from smks_core.src.maya.selection.pymel import get_selected_items
from smks_core.src.maya.selection.pymel import get_selected_edges
from smks_core.src.python.properties import ctrl_property

from supa.lib.py_tools.features.rigging_dialog.controller.\
    rigging_dialog_controller import RiggingDialogController
from supa.lib.py_tools.qt.input_dialogs.name_input_dialog import (
    NameInputDialog)
from supa.lib.py_tools.qt.widgets.item_input_widget import ItemInputWidget
from supa import resources
from supa.lib.py_tools.qt.dialogs.error_dialog import ErrorDialog
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon
from supa.lib.py_tools.qt.tools import get_nice_name, get_tool_tip


class RivetsWidget(QtWidgets.QWidget):
    """Rivets Ui."""

    # Read/wright properties
    # default value is defined in this class.
    # edges = ctrl_property('radius', [])
    item_ref_position = ctrl_property('item_ref_position', '')
    cancel_null = ctrl_property('cancel_null', False)
    check_twist = ctrl_property('check_twist', True)
    delete_tmp_curves = ctrl_property('delete_tmp_curves', True)
    # Read only properties
    rivet_suffix = ctrl_property('rivet_suffix', 'rivet')
    transform_type = ctrl_property('transform_type')
    shape_type = ctrl_property('shape_type')
    shape_preset = ctrl_property('shape_preset')

    @property
    def aim_axis(self):
        return self.controller.aim_axis

    @property
    def edges(self):
        return self.controller.edges



    @staticmethod
    def _get_icon(icon_name):
        # icon_path = ressources_manager.get_icon_path(icon_name)
        # pixmap = QtGui.QPixmap(icon_path)
        # return QtGui.QIcon(pixmap)
        return SmartIcon(icon_name)

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)

        self._controller = None

        # Qt ------------------------------------------------------------------
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        h_layout = QHBoxLayout()

        check_box_layout = QHBoxLayout()

        callback = self._add_ref_pos_item
        # tooltip = utils.get_tool_tip(callback)

        self.ref_item_holder = ItemInputWidget(label=False, icon='ref_position',
                                               item_type='Ref Position Item')

        load_ref_item_button = SmartButton(callback, SmartIcon(
            'ref_position'), label=False)

        check_box_layout.addWidget(load_ref_item_button)
        # check_box_layout.addWidget(self.ref_item_position_line)

        buttons_layout = QGridLayout()

        # Add Cancel Null
        callback = self._add_cancel_null
        name = get_nice_name(callback)
        self.cancel_null_check_box = QtWidgets.QCheckBox(name)
        self.cancel_null_check_box.setToolTip(get_tool_tip(callback))
        self.cancel_null_check_box.stateChanged.connect(callback)

        h_layout.addWidget(self.ref_item_holder)
        h_layout.addWidget(self.cancel_null_check_box)
        # ---------------------------------------------------------------------

        self.create_rivets_button = SmartButton(icon=SmartIcon('rivet'))
        self.create_riveted_controller_button = SmartButton(
                icon=SmartIcon('riveted_controller'))
        self.parent_to_rivet_on_plane_button = SmartButton(
                icon=SmartIcon('rivet_on_plane'))
        buttons_layout.addWidget(self.create_rivets_button, 1, 0)
        buttons_layout.addWidget(self.create_riveted_controller_button, 1, 1)
        buttons_layout.addWidget(self.parent_to_rivet_on_plane_button, 1, 2)

        layout.addLayout(h_layout)
        layout.addLayout(buttons_layout)
        layout.addStretch()
        self.setLayout(layout)
        # ---------------------------------------------------------------------

    @property
    def controller(self) -> RiggingDialogController:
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
        selected_items = get_selected_items()
        if selected_items:
            self.item_ref_position = selected_items[0]
        else:
            self.item_ref_position = ''
        self._update_ref_item_position_line()

    def _check_input_edges(self):
        self.edges = get_selected_edges()
        message = 'Please Select 2 edges.'
        if self.edges:
            if len(self.edges) == 2:
                return True

        LOGGER.error(message)
        ErrorDialog(message).exec_()
        return False

    def _create_rivet(self):
        """Create an item that will stick between two given edges."""
        if self._check_input_edges():
            LOGGER.debug(
                '{}self.edges: {}'.format(SPACE, self.edges))
            LOGGER.debug(
                '{}self.item_ref_position: {}'
                .format(SPACE, self.item_ref_position))

            name_dialog = NameInputDialog(parent=self)
            if not name_dialog.exec_():
                raise RuntimeError('Aborted by user.')

            name = name_dialog.textValue()

            LOGGER.debug('Creating rivet...')
            create_rivet(edges=self.edges, transform_type=self.transform_type,
                         shape_type=self.shape_type,
                         shape_preset=self.shape_preset,
                         shape_direction=self.aim_axis,
                         item_ref_position=self.item_ref_position,
                         check_twist=self.check_twist, name=name,
                         delete_tmp_curves=self.delete_tmp_curves,
                         rivet_suffix=self.rivet_suffix, )

    def _create_riveted_controller(self):
        """
        Riveted Controller.

        Create a simple hierarchy (with an optionnal cancel null) that will
        stick between two given edges.
        """
        if self._check_input_edges():
            LOGGER.debug('Creating riveted controller...')
            name_dialog = NameInputDialog(parent=self)

            if name_dialog.exec_():
                name = name_dialog.textValue()

            create_riveted_controllers(
                    edges=self.edges, transform_type=self.transform_type,
                    shape_type=self.shape_type,
                    shape_preset=self.shape_preset,
                    shape_direction=self.aim_axis,
                    item_ref_position=self.ref_item_holder.get(),
                    core_name=self.controller.get_base_name(),
                    cancel_null=self.cancel_null, )

    def _parent_to_rivet_on_plane(self):
        print('_parent_to_rivet_on_plane')
        LOGGER.info(f'plane_normal: {self.aim_axis}')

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

    def set_controller(self, controller: RiggingDialogController):
        self._controller = controller
        self.ref_item_holder.subscribe(self._update_ref_item_position)
        self.cancel_null_check_box.setChecked(self.cancel_null)
        self.ref_item_holder.set(self.item_ref_position)

        settings = {
            self.create_rivets_button             : self._create_rivet,
            self.create_riveted_controller_button: self._create_riveted_controller,
            self.parent_to_rivet_on_plane_button : self._parent_to_rivet_on_plane}
        for button, callback in settings.items():
            button.subscribe(callback)
