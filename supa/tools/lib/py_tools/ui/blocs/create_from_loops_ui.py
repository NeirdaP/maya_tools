"""Create From Loops Ui Module."""
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import dialogs, smart_widgets as sw
from supa.tools.lib.py_tools.qt import extendable_model
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt import utils, combo_boxes
from smks_core.utils.maya import selection, name, display, maya_qt
from smks_core.rigging import create_placed_item, rig_tools


SPACE = ' ' * 4


class GenerateFromLoopsModel(extendable_model.ExtendableModel):
    """Attributes holder model."""

    def __init__(self):
        """Initialize constructor."""
        super(GenerateFromLoopsModel, self).__init__()
        self.loops_selection_seq = []
        self.ups_selection_seq = []
        self.reselect_loop_idx = 0
        self.reselect_up_idx = 0

        self.parent_items = 2
        self.show_local_axis = True
        self.orient_items = True

        self.base_name = ''
        self.orient = 2
        self.suffix = ''
        self.mirror_plane_index = 0


class CreateFromLoopsUi(QtWidgets.QWidget):
    """Create From Loops."""

    def __init__(self, model, parent=None):
        """Initialize Constructor."""
        super(CreateFromLoopsUi, self).__init__(parent=parent)
        self.model = model

        layout = QtWidgets.QVBoxLayout()
        grid_layout = QtWidgets.QGridLayout()
        layout_settings = (
            (
                'Loop',
                {
                    'buttons':
                    (
                        self._add_loop_selection,
                        self._remove_last_loop_selection,
                        self._reset_loop_selection,
                        self._reselect_loop_selection,
                    ),
                    'lines':
                    (
                        self.model.loops_selection_seq,
                        self.model.reselect_loop_idx
                    )
                }
            ),
            (
                'Up',
                {
                    'buttons':
                    (
                        self._add_up_selection,
                        self._remove_last_up_selection,
                        self._reset_up_selection,
                        self._reselect_up_selection,
                    ),
                    'lines':
                    (
                        self.model.ups_selection_seq,
                        self.model.reselect_up_idx
                    )
                }
            )
        )
        line_edits = []
        for row, (label_str, settings) in enumerate(layout_settings):
            label = QtWidgets.QLabel(label_str)

            # columns = (0, 1, 2, 4)

            for callback, column in zip(settings.get('buttons'), (0, 1, 2, 4)):
                key = callback.__name__.split('_')[1]
                icon = sw.SmartIcon(key)
                button = sw.SmartButton(callback, icon, label=False)
                grid_layout.addWidget(button, row, column)

            for variable, column in zip(settings.get('lines'), (3, 5)):
                line_edit = QtWidgets.QLineEdit()
                line_edit.setEnabled(False)
                grid_layout.addWidget(line_edit, row, column)
                line_edits.append(line_edit)

        logging.debug(
            'line_edits: {}'.format(
                ['{}- {}'.format(SPACE, _) for _ in line_edits]))

        self.loops_selection_line = line_edits[0]
        self.ups_selection_line = line_edits[2]
        self.reselect_loop_line = line_edits[1]
        self.reselect_up_line = line_edits[3]

        # Option check boxes
        options_layout = QtWidgets.QHBoxLayout()

        settings = (
            (self._parent_items, self.model.parent_items),
            (self._orient_items, self.model.orient_items),
            (self._show_local_axis, self.model.show_local_axis),
        )
        for callback, model_var in settings:
            sub_layout = QtWidgets.QHBoxLayout()
            check_box = QtWidgets.QCheckBox()
            check_box.setChecked(model_var)
            check_box.stateChanged.connect(callback)
            label = QtWidgets.QLabel(utils.get_nice_name(callback))
            sub_layout.addWidget(check_box)
            sub_layout.addWidget(label)
            sub_layout.addStretch()
            options_layout.addLayout(sub_layout)

        label = QtWidgets.QLabel('Mirror Plane')
        self.mirror_plane_combo_box = combo_boxes.MirrorPlaneComboBox()
        self.mirror_plane_combo_box.currentIndexChanged.connect(
            self._set_mirror_plane)
        self.mirror_plane_combo_box.setCurrentIndex(
            self.model.mirror_plane_index)
        options_layout.addWidget(self.mirror_plane_combo_box)

        # Create Placed Items button ------------------------------------------
        callback = self._create_from_loops
        self.generate_items_from_loops_button = sw.SmartButton(
            callback, icon=sw.SmartIcon('loops'))
        # ---------------------------------------------------------------------

        layout.addLayout(grid_layout)
        layout.addLayout(options_layout)
        layout.addWidget(self.generate_items_from_loops_button)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    @property
    def mirror_plane(self):
        return self.mirror_plane_combo_box.get()

    def _set_mirror_plane(self, index):
        self.model.mirror_plane_index = index
        logging.debug('self.model.mirror_plane_index: {}'.format(
            self.model.mirror_plane_index))
        logging.debug('self.mirror_plane: {}'.format(self.mirror_plane))

    def _initialize(self):
        self.model.reselect_loop_idx = 0
        self.model.reselect_up_idx = 0

        self._update_loops()
        self._update_reselect_loop_line()

        self._update_ups()
        self._update_reselect_up_line()

    # QCheckBoox stateChanged callbacks
    def _orient_items(self, state):
        logging.debug('State changed: {}'.format(state))
        self.model.orient_items = state
        print 'self.model.orient_items: {}'.format(self.model.orient_items)

    def _parent_items(self, state):
        logging.debug('State changed: {}'.format(state))
        self.model.parent_items = state
        print 'self.model.parent_items: {}'.format(self.model.parent_items)

    def _show_local_axis(self, state):
        logging.debug('State changed: {}'.format(state))
        self.model.show_local_axis = state
        logging.debug(
            'self.model.show_local_axis: {}'.format(
                self.model.show_local_axis))

    # Center Selection
    def _update_loops(self):
        logging.debug(
            'self.loops_selection_line: {}'.format(self.loops_selection_line))
        self.loops_selection_line.setText(
            str(len(self.model.loops_selection_seq)))

    @maya_qt.warn_symmetry
    def _add_loop_selection(self):
        """
        Add a new selection group.

        Which center will be the center of the created items.
        """
        selected_items = selection.get_selected_items()
        self.model.loops_selection_seq.append(selected_items)
        self._update_loops()

    def _update_reselect_loop_line(self):
        self.reselect_loop_line.setText(
            str(self.model.reselect_loop_idx + 1))

    def _reselect_loop_selection(self):
        """Reselect each loop selection group from the stored selections."""
        i = self.model.reselect_loop_idx
        selection.select_items(self.model.loops_selection_seq[i])
        self._update_reselect_loop_line()
        if i < len(self.model.loops_selection_seq) - 1:
            self.model.reselect_loop_idx += 1
        else:
            self.model.reselect_loop_idx = 0

    def _remove_last_loop_selection(self):
        """Remove last selection group from the stored selections."""
        selected_items = selection.get_selected_items()
        print selected_items
        del self.model.loops_selection_seq[-1]
        self._update_loops()

    def _reset_loop_selection(self):
        """Reset all previously made selections."""
        self.model.loops_selection_seq = []
        self._update_loops()

    # Up Selection
    def _update_ups(self):
        logging.debug(
            'self.ups_selection_line: {}'.format(self.ups_selection_line))
        self.ups_selection_line.setText(str(len(self.model.ups_selection_seq)))

    @maya_qt.warn_symmetry
    def _add_up_selection(self):
        """
        Add a new selection group which center will be the up of the
        created items.
        """
        selected_items = selection.get_selected_items()
        logging.debug(selected_items)
        self.model.ups_selection_seq.append(selected_items)
        self._update_ups()

    def _update_reselect_up_line(self):
        self.reselect_up_line.setText(str(self.model.reselect_up_idx + 1))

    def _reselect_up_selection(self):
        """Reselect each up selection group from the stored selections."""
        i = self.model.reselect_up_idx
        selection.select_items(self.model.ups_selection_seq[i])
        self._update_reselect_up_line()
        if i < len(self.model.ups_selection_seq) - 1:
            self.model.reselect_up_idx += 1
        else:
            self.model.reselect_up_idx = 0

    def _remove_last_up_selection(self):
        """Remove last selection group from the stored selections."""
        selected_items = selection.get_selected_items()
        logging.debug('selected_items: {}'.format(selected_items))
        del self.model.ups_selection_seq[-1]
        self._update_ups()

    def _reset_up_selection(self):
        """Reset all previously made selections."""
        self.model.ups_selection_seq = []
        self._update_ups()

    def get_pre_filled_base_name(self):
        """Get pre filled base name."""
        base_name = ''
        if self.model.base_name:
            # Get Input base_name by default
            base_name = self.model.base_name
        else:
            # Get base_name from first selected item
            search_replace = {'_msh': '', '_geo': ''}
            base_names = selection.get_selected_transforms()
            base_name = 'placed_{}'.format(self.model.transform_type)
            if base_names:
                base_name = base_names[0]
            base_name = name.filter_name(
                base_name,
                show_namespace=False,
                search_replace=search_replace)
        return base_name

    def _check_inputs(self):
        logging.debug(
            'self.model.transform_type: {}'.format(self.model.transform_type))
        if not self.model.transform_type:
            warning_dialog = dialogs.WarningDialog(
                "Please specify a transform_type first")
            warning_dialog.exec_()
            return False
        return True

    def _query_base_name(self):
        my_instance = dialogs.NameInputDialog(
            self.get_pre_filled_base_name(), parent=self)
        if my_instance.exec_():
            return my_instance.textValue()

    def _create_from_loops(self):
        """Create multiple items at the loop of each provided selection."""
        if not self._check_inputs():
            return False
        base_name = self._query_base_name()
        logging.debug('base_name: {}'.format(base_name))

        if base_name:
            loops = self.model.loops_selection_seq
            ups = self.model.ups_selection_seq
            if len(loops) != len(ups):
                logging.warning('More Centers than Ups provided.')
            max_amount = len(loops)
            if len(ups) > len(loops):
                max_amount = len(ups)

            for i in range(max_amount):
                if i in range(len(loops)):
                    loop = loops[i]
                up = ''
                if ups:
                    if i in range(len(ups)):
                        up = ups[i]
                logging.debug('Center: {} || Up: {}'.format(loop, up))

            placed_items = create_placed_item.create_placed_items(
                items=self.model.loops_selection_seq,
                transform_type=self.model.transform_type,
                shape_type=self.model.shape_type,
                shape_preset=self.model.shape_preset,
                ups=self.model.ups_selection_seq,
                orient=self.model.orient,
                auto_parent=self.model.parent_items,
                local_axis=self.model.show_local_axis,
                name=base_name,
                suffix=self.model.suffix,
                mirror_plane=self.mirror_plane)

            logging.debug(
                'self.model.auto_rig: {}'.format(self.model.auto_rig))
            if self.model.auto_rig:
                logging.debug(
                    "{}Auto_rigging {} placed_items...".format(
                        SPACE, len(placed_items)))
                controllers, followers_dict = rig_tools.rig_items(
                    placed_items,
                    shape_preset=self.model.selected_shape,
                    add_nulls=self.model.add_nulls,
                    base_name=self.model.base_name,
                    direction=self.model.shape_direction,
                    scale=(1, 1, 1),
                    rig_mode=self.model.rig_mode)
                logging.debug('controllers:')
                for controller in controllers:
                    logging.debug('{}- {}'.format(SPACE, controller))
                if controllers:
                    if self.model.auto_color:
                        logging.debug('Applying auto_color ...')
                        display.set_auto_color(controllers)
                    return True

    def _update_buttons_display(self):
        icon_path = ressources_manager.get_icon_path(self.model.item_type)
        logging.debug('icon_path: {}'.format(icon_path))
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)
        logging.debug(
            'self.generate_items_from_loops_button: {}'.format(
                self.generate_items_from_loops_button))

        new_text = ('Create Placed {}s'.format(self.model.item_type))
        logging.debug('new_text: {}'.format(new_text))

        self.generate_items_from_loops_button.setText(new_text)
        self.generate_items_from_loops_button.setIcon(icon)
