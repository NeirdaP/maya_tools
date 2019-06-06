import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import dialogs
from supa.tools.lib.ui.tools import icons, utils
from supa.tools.lib.py_tools.maya import selection, name, display
from supa.tools.lib.py_tools.rigging import create_placed_item, rig_tools

reload(dialogs)
reload(icons)
reload(utils)
reload(selection)
reload(name)
reload(display)
reload(create_placed_item)
reload(rig_tools)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

SPACE = ' ' * 4


class GenerateFromLoopsModel(object):
    def __init__(self):
        super(GenerateFromLoopsModel, self).__init__()
        self.centers_selection_seq = []
        self.ups_selection_seq = []
        self.reselect_center_idx = 0
        self.reselect_up_idx = 0

        self.parent_items = 2
        self.show_local_axis = True
        self.orient_items = True

        self.base_name = ''
        self.orient = 2
        self.suffix = ''
        self.auto_mirror = False


class CreateFromLoopsUi(QtWidgets.QWidget):
    '''
        Create From Loops
    '''
    def __init__(self, model, parent=None):

        super(CreateFromLoopsUi, self).__init__(parent=parent)
        self.model = model

        layout = QtWidgets.QVBoxLayout()
        grid_layout = QtWidgets.QGridLayout()
        layout_settings = (
            (
                'Loop', {
                    'add': self._add_center_selection,
                    'select': self._reselect_center_selection,
                    'reselect_idx': self.model.reselect_center_idx,
                    'remove': self._remove_last_center_selection,
                    'reset': self._reset_center_selection,
                    'seq': self.model.centers_selection_seq
                }
            ),
            (
                'Up', {
                    'add': self._add_up_selection,
                    'select': self._reselect_up_selection,
                    'reselect_idx': self.model.reselect_up_idx,
                    'remove': self._remove_last_up_selection,
                    'reset': self._reset_up_selection,
                    'seq': self.model.ups_selection_seq
                }
            )
        )
        line_edits = []
        reselect_lines = []
        for i, (label, settings) in enumerate(layout_settings):
            add_button = QtWidgets.QPushButton('Add {}'.format(label))
            add_button.clicked.connect(settings.get('add'))
            add_button.setToolTip(
                'Add a new selection group which center will be the {} of '
                'the created items'.format(label))

            line_edit = QtWidgets.QLineEdit()
            line_edit.setEnabled(False)
            seq_variable = settings.get('seq')
            line_edit.setText(str(len(seq_variable)))

            reselect_button = QtWidgets.QPushButton('Reselect')
            reselect_button.clicked.connect(settings.get('select'))
            reselect_button.setToolTip(
                'Reselect each selection group from the stored selections.')

            reselect_line = QtWidgets.QLineEdit()
            reselect_line.setEnabled(False)
            reselect_idx_variable = settings.get('reselect_idx')
            reselect_line.setText(str(reselect_idx_variable))

            remove_button = QtWidgets.QPushButton('Remove Last')
            remove_button.clicked.connect(settings.get('remove'))
            remove_button.setToolTip(
                'Remove last selection group from the stored selections.')

            reset_button = QtWidgets.QPushButton('Reset')
            reset_button.clicked.connect(settings.get('reset'))
            reset_button.setToolTip('Reset all previously made selections.')

            grid_layout.addWidget(add_button, i, 0)
            grid_layout.addWidget(line_edit, i, 1)
            grid_layout.addWidget(reselect_button, i, 2)
            grid_layout.addWidget(reselect_line, i, 3)
            grid_layout.addWidget(remove_button, i, 4)
            grid_layout.addWidget(reset_button, i, 5)
            line_edits.append(line_edit)
            reselect_lines.append(reselect_line)
        self.centers_selection_line, self.ups_selection_line = line_edits
        self.reselect_center_line, self.reselect_up_line = reselect_lines

        # Option check boxes
        options_layout = QtWidgets.QHBoxLayout()

        settings = (
            (self._parent_items, self.model.parent_items),
            (self._orient_items, self.model.orient_items),
            (self._show_local_axis, self.model.show_local_axis),
            (self._auto_mirror, self.model.auto_mirror),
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

        # Create Placed Items button ------------------------------------------
        callback = self._generate_items_from_loops
        name = utils.get_nice_name(callback)
        tooltip = utils.get_tool_tip(callback)
        self.generate_items_from_loops_button = QtWidgets.QPushButton(name)
        self.generate_items_from_loops_button.clicked.connect(callback)
        self.generate_items_from_loops_button.setToolTip(tooltip)
        # ---------------------------------------------------------------------

        layout.addLayout(grid_layout)
        layout.addLayout(options_layout)
        layout.addWidget(self.generate_items_from_loops_button)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.model.reselect_center_idx = 0
        self.model.reselect_up_idx = 0

    # QCheckBoox stateChanged callbacks
    def _orient_items(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.model.orient_items = state
        print 'self.model.orient_items: {}'.format(self.model.orient_items)

    def _parent_items(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.model.parent_items = state
        print 'self.model.parent_items: {}'.format(self.model.parent_items)

    def _auto_mirror(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.model.auto_mirror = state
        LOGGER.debug(
            'self.model.auto_mirror: {}'
            .format(self.model.auto_mirror))

    def _show_local_axis(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.model.show_local_axis = state
        LOGGER.debug(
            'self.model.show_local_axis: {}'.format(
                self.model.show_local_axis))

    # Center Selection
    def _add_center_selection(self):
        selected_items = selection.get_selected_items()
        self.model.centers_selection_seq.append(selected_items)
        self.centers_selection_line.setText(
            str(len(self.model.centers_selection_seq)))

    def _update_reselect_center_line(self):
        self.reselect_center_line.setText(
            str(self.model.reselect_center_idx + 1))

    def _reselect_center_selection(self):
        i = self.model.reselect_center_idx
        selection.select_items(self.model.centers_selection_seq[i])
        self._update_reselect_center_line()
        if i < len(self.model.centers_selection_seq) - 1:
            self.model.reselect_center_idx += 1
        else:
            self.model.reselect_center_idx = 0

    def _remove_last_center_selection(self):
        selected_items = selection.get_selected_items()
        print selected_items
        del self.model.centers_selection_seq[-1]
        self.centers_selection_line.setText(
            str(len(self.model.centers_selection_seq)))

    def _reset_center_selection(self):
        self.model.centers_selection_seq = []
        self.centers_selection_line.setText(
            str(len(self.model.centers_selection_seq)))

    # Up Selection
    def _add_up_selection(self):
        selected_items = selection.get_selected_items()
        print selected_items
        self.model.ups_selection_seq.append(selected_items)
        self.ups_selection_line.setText(str(len(self.model.ups_selection_seq)))

    def _update_reselect_up_line(self):
        self.reselect_up_line.setText(str(self.model.reselect_up_idx + 1))

    def _reselect_up_selection(self):
        i = self.model.reselect_up_idx
        selection.select_items(self.model.ups_selection_seq[i])
        self._update_reselect_up_line()
        if i < len(self.model.ups_selection_seq) - 1:
            self.model.reselect_up_idx += 1
        else:
            self.model.reselect_up_idx = 0

    def _remove_last_up_selection(self):
        selected_items = selection.get_selected_items()
        print selected_items
        del self.model.ups_selection_seq[-1]
        self.ups_selection_line.setText(str(len(self.model.ups_selection_seq)))

    def _reset_up_selection(self):
        self.model.ups_selection_seq = []
        self.ups_selection_line.setText(str(len(self.model.ups_selection_seq)))

    def get_pre_filled_base_name(self):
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
        logger = logging.getLogger('_check_inputs')
        logger.setLevel(logging.INFO)

        logger.debug(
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

    def _generate_items_from_loops(self):
        '''
            Create multiple items at the center of each provided selection
        '''
        if not self._check_inputs():
            return False

        logger = logging.getLogger('_generate_items_from_loops')
        logger.setLevel(logging.INFO)

        base_name = self._query_base_name()
        logger.debug('base_name: {}'.format(base_name))

        if base_name:
            centers = self.model.centers_selection_seq
            ups = self.model.ups_selection_seq
            if len(centers) != len(ups):
                logger.warning('More Centers than Ups provided.')
            max_amount = len(centers)
            if len(ups) > len(centers):
                max_amount = len(ups)

            for i in range(max_amount):
                if i in range(len(centers)):
                    center = centers[i]
                up = ''
                if ups:
                    if i in range(len(ups)):
                        up = ups[i]
                logger.debug('Center: {} || Up: {}'.format(center, up))

            placed_items = create_placed_item.create_placed_items(
                items=self.model.centers_selection_seq,
                transform_type=self.model.transform_type,
                shape_type=self.model.shape_type,
                shape_preset_name=self.model.shape_preset,
                ups=self.model.ups_selection_seq,
                orient=self.model.orient,
                auto_parent=self.model.parent_items,
                local_axis=self.model.show_local_axis,
                name=base_name,
                suffix=self.model.suffix,
                auto_mirror=self.model.auto_mirror)

            logger.debug('self.model.auto_rig: {}'.format(self.model.auto_rig))
            if self.model.auto_rig:
                logger.debug(
                    "{}Auto_rigging {} placed_items...".format(
                        SPACE, len(placed_items)))
                controllers = rig_tools.rig_items(
                    placed_items,
                    shape_type=self.model.selected_shape,
                    add_nulls=self.model.add_nulls,
                    base_name=self.model.base_name,
                    direction=self.model.shape_direction,
                    scale=(1, 1, 1),
                    rig_mode=self.model.rig_mode)
                logger.debug('controllers:')
                for controller in controllers:
                    logger.debug('{}- {}'.format(SPACE, controller))
                if controllers:
                    if self.model.auto_color:
                        logger.debug('Applying auto_color ...')
                        display.set_auto_color(controllers)
                    return True

    def _update_buttons_display(self):
        logger = logging.getLogger('_update_buttons_display')
        logger.setLevel(logging.INFO)

        icon_path = icons.get_maya_icon(self.model.item_type)
        logger.debug('icon_path: {}'.format(icon_path))
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)
        logger.debug(
            'self.generate_items_from_loops_button: {}'.format(
                self.generate_items_from_loops_button))

        new_text = ('Create Placed {}s'.format(self.model.item_type))
        logger.debug('new_text: {}'.format(new_text))

        self.generate_items_from_loops_button.setText(new_text)
        self.generate_items_from_loops_button.setIcon(icon)
