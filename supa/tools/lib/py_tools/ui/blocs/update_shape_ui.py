import traceback
import logging
import os
from qtpy import QtGui, QtWidgets
from smks_core.utils.maya import selection, shapes
from smks_core.rigging import lib, update_item_shape
from smks_core.rigging import curve_tools, create
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt import decorators, dialogs, extendable_model
from supa.tools.lib.py_tools.qt import smart_widgets as sw, holders
from smks_core.pipe import path_tools


SPACE = ' ' * 4


class UpdateShapeUiModel(extendable_model.ExtendableModel):
    """UpdateShapeUiModel Class."""

    def __init__(self):
        """Constructor."""
        super(UpdateShapeUiModel, self).__init__()
        self.replace_shape = 2


class UpdateShapeUi(QtWidgets.QWidget):
    """
    UpdateShapeUi Class.

    Update (add/replace) selected item's shape.
    """

    def __init__(self, model=None, controller=None, parent=None):
        """Constructor."""
        super(UpdateShapeUi, self).__init__(parent=parent)
        self.model = model
        self.controller = controller

        layout = QtWidgets.QVBoxLayout()

        update_shape_group_box = QtWidgets.QGroupBox('Update Shape')

        update_shape_layout = QtWidgets.QVBoxLayout()
        # update_shape_layout.setContentsMargins(0, 0, 0, 0)

        # Replace check Box ---------------------------------------------------
        replace_shape_layout = QtWidgets.QHBoxLayout()

        self.replace_shape_check_box = QtWidgets.QCheckBox()
        self.replace_shape_check_box.setToolTip(
            'Check if you want any previous shape to be removed during the '
            'update\nUncheck if you want to keep previous shape during the '
            'update')
        self.replace_shape_check_box.stateChanged.connect(
            self._replace_shape_check_box_state_changed)

        replace_shape_label = QtWidgets.QLabel('Replace Shape')

        # Update from Selected ------------------------------------------------
        update_from_selected_layout = QtWidgets.QGridLayout()
        reverse_axis_label = QtWidgets.QLabel('Mirror Axis')
        reverse_axis_combo_box = QtWidgets.QComboBox()
        reverse_axis_combo_box.setToolTip(
            'Choose a local axis if you want to mirror the new updated shape '
            'along.')
        for axis in ('None', 'X', 'Y', 'Z'):
            reverse_axis_combo_box.addItem(axis)
        reverse_axis_combo_box.currentIndexChanged[unicode].connect(
            self._reverse_axis_combo_box_current_index_changed)
        reverse_axis_combo_box.setCurrentIndex(0)
        self.model.shape_scale = (1, 1, 1)
        update_from_selected_layout.addWidget(reverse_axis_label, 0, 1)
        update_from_selected_layout.addWidget(reverse_axis_combo_box, 1, 1)
        # ----------------------------------------------------------------------

        replace_shape_layout.addWidget(self.replace_shape_check_box)
        replace_shape_layout.addWidget(replace_shape_label)
        replace_shape_layout.addLayout(update_from_selected_layout)
        replace_shape_layout.addStretch()
        # ----------------------------------------------------------------------

        # From options Layout -------------------------------------------------
        from_options_layout = QtWidgets.QHBoxLayout()

        self.controller_holder = holders.SmartHolder(
            icon='target', item_type='controller')
        buttons = []
        settings = (
            (self._from_shape_preset, 'switch'),
            (self._with_locator_shape, 'locator'),
            (self._from_last_selected_item, 'switch'),
            (self._from_selected_vertices, 'switch'))
        for callback, icon in settings:
            buttons.append(sw.SmartButton(callback, icon=sw.SmartIcon(icon)))
        settings = (
            (buttons[:3]),
            (self.controller_holder, buttons[3]))
        for widgets in settings:
            group_box = QtWidgets.QWidget()
            group_layout = QtWidgets.QVBoxLayout()
            group_layout.setContentsMargins(0, 0, 0, 0)
            for widget in widgets:
                group_layout.addWidget(widget)
            group_box.setLayout(group_layout)
            from_options_layout.addWidget(group_box)
        # ----------------------------------------------------------------------

        update_shape_layout.addLayout(replace_shape_layout)
        update_shape_layout.addLayout(from_options_layout)

        update_shape_group_box.setLayout(update_shape_layout)

        layout.addWidget(update_shape_group_box)

        select_cvs_button = sw.SmartButton(self.select_cvs)
        layout.addWidget(select_cvs_button)

        h_layout = QtWidgets.QHBoxLayout()

        settings = (
            (self.export_shape_data, 'shape_export'),
            (self.import_shape_data, 'shape_import')
        )
        for callback, icon in settings:
            button = sw.SmartButton(callback=callback, icon=sw.SmartIcon(icon))
            h_layout.addWidget(button)
        layout.addLayout(h_layout)

        # Update Selection's shape Button -------------------------------------
        self.update_shape_from_lib_button = sw.SmartButton(
            self._from_shape_preset)
        # ----------------------------------------------------------------------

        layout.addStretch()
        self.setLayout(layout)

        self._initialize()

    @property
    def transform_type(self):
        return self.model.transform_type

    @property
    def shape_preset(self):
        return self.model.shape_preset

    @property
    def shape_direction(self):
        return self.model.shape_direction

    @property
    def replace_shape(self):
        return self.model.replace_shape

    @property
    def selected_items(self):
        return selection.get_selected_items()

    @property
    def selected_curves(self):
        return selection.get_selected_curves()

    @property
    def selected_shape(self):
        logging.debug('self.model.selected_shape: {}'.format(
            self.model.selected_shape))
        return self.model.selected_shape

    @property
    def shape_scale(self):
        logging.debug('self.model.shape_scale: {}'.format(
            self.model.shape_scale))
        return self.model.shape_scale

    # Private methods #########################################################
    def _initialize(self):
        self._update_replace_shape_check_box()
        selection.track_select_order()

    def _update_replace_shape_check_box(self):
        logging.debug("setting self.replace_shape to {}".format(
            self.replace_shape))
        self.replace_shape_check_box.setChecked(self.replace_shape)

    def _replace_shape_check_box_state_changed(self, state):
        self.model.replace_shape = state
        logging.debug("self.replace_shape: {}".format(self.replace_shape))

    @decorators.notify_user
    def _from_shape_preset(self):
        """Use selected shape preset to update selected transforms' shape."""
        selected_items = self.selected_items

        logging.debug('Creating ref shape item...')
        logging.debug('{}self.shape_preset: {}'.format(
            SPACE, self.shape_preset))
        ref_shape_item = create.create_preset_curve(
            shape_preset=self.shape_preset,
            transform_type=self.transform_type,
            shape_direction=self.shape_direction,
            scale=(1,) * 3,
            name='new_preset_curve#')
        logging.debug('{}- ref_shape_item: {}'.format(SPACE, ref_shape_item))
        try:
            logging.debug('Updating selected_items with ref shape item...')
            logging.debug('{}- selected_items: {}'.format(
                SPACE, selected_items))
            logging.debug('{}- ref_shape_item: {}'.format(
                SPACE, ref_shape_item))
            update_item_shape.add_shape_to_items(
                selected_items, ref_shape_item,
                replace_shape=self.replace_shape)
            selection.select_items(selected_items, replace=True)
        except Exception as e:
            traceback.print_exc()
            logging.error(e)

    def _reverse_axis_combo_box_current_index_changed(self, axis):
        if axis == 'X':
            self.model.shape_scale = (-1, 1, 1)
        elif axis == 'Y':
            self.model.shape_scale = (1, -1, 1)
        elif axis == 'Z':
            self.model.shape_scale = (1, 1, -1)
        else:
            self.model.shape_scale = (1, 1, 1)

    def _from_last_selected_item(self):
        """Update Selected items' shapes from the last item's shape."""
        logging.debug('Updating shapes...')
        selected_items = selection.get_selected_items()
        if not selected_items:
            logging.error('Select at least one item first.')
            return False
        items = selected_items
        shape_ref_item = selected_items[-1]
        if len(selected_items) > 1:
            items = selected_items[:-1]

        logging.debug('items: {}'.format(items))
        logging.debug('shape_ref_item: {}'.format(shape_ref_item))
        update_item_shape.update_items_shape(
            items, shape_ref_item, replace_shape=self.replace_shape,
            scale=self.model.shape_scale)

    def _from_selected_vertices(self):
        """Update shape from selected vertices (Selection Order Sensitive)."""
        vtx = selection.get_selected_items(os=True, fl=True)
        curve_tools.CurveTools.curve_from_vertices(
            transform_ref=self.controller_holder.get(),
            components_selection=vtx,
            delete_original_shapes=self.model.replace_shape)

    def _update_update_shape_from_lib_button_label(self, message=None):
        if message:
            logging.debug(message)
        icon_path = ressources_manager.get_icon_path(self.selected_shape)

        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)
        buttons = (
            (self.update_shape_from_lib_button, 's'),)
        for button, plural in buttons:
            button.setText(
                "Update Controllers with '{}' shape".format(
                    self.selected_shape, plural))
            button.setIcon(icon)

    # def _with_locator_shape(self):
    #     logger = logging.getLogger(
    #         '_add_locator_shape_to_selection_button_clicked')
    #     logging.debug('start...')
    #     selected_transforms = selection.get_selected_transforms()
    #     if not selected_transforms:
    #         logging.error('Please select transforms first.')
    #         return False
    #     shapes.add_locator_shape_to_items(selected_transforms)
    #     return True

    def _with_locator_shape(self):
        selected_items = selection.get_selected_items()

        ref_shape_item = create.create_items(
            transform_type=lib.DEFAULT_TRANSFORM_TYPE,
            shape_type='locator',
            shape_preset=None,
            shape_direction=None,
            # ref_transforms=selected_items,
            # matrix=list(IDENTITY),
            # scale=(1,)*3,
            # name='new_item#',
        )
        logging.debug('Created item: {}'.format(ref_shape_item))
        # ref_shape_item = create.create_preset_curve(
        #     shape_preset=self.shape_preset,
        #     transform_type=self.model.transform_type,
        #     shape_direction=self.model.shape_direction,
        #     scale=(1,)*3,
        #     name='new_preset_curve#')

        try:
            update_item_shape.add_shape_to_items(
                selected_items, ref_shape_item,
                replace_shape=self.model.replace_shape)
            selection.select_items(selected_items, replace=True)
        except Exception as e:
            traceback.print_exc()
            logging.error(e)

    def select_cvs(self):
        """Select CVs."""
        selected_items = selection.get_selected_items()
        atomic_components = shapes.get_atomic_components(selected_items)
        selection.select_items(atomic_components)

    # Public methods ##########################################################
    def set_a_shape_manager_ui(self):
        """."""
        if self.model.item_type_ui:
            logging.debug(
                'self.model.item_type_ui: {}'.format(self.model.item_type_ui))
            logging.debug(
                'Asking controller {} to register'.format(self.controller))

            self.controller.register(
                publisher=self.model.shape_manager_ui,
                subscriber=self,
                event='Shape Type Changed',
                callback=self._update_update_shape_from_lib_button_label)
            self.model.shape_manager_ui.initialize()

    def check_export_items(self):
        """Check Export Items."""
        return True

    @decorators.notify_user
    def export_shape_data(self):
        """Export Shape data from selected items."""
        items_amount = len(self.selected_curves)

        self.confirm_dialog = dialogs.ConfirmDialog(
            "{} items selected.\n\nDo you want to export these shapes data?"
            .format(items_amount))
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            raise RuntimeError('Export cancelled.')

        if self.check_export_items():
            destination_file_path = path_tools.get_default_file_path(
                scene_type='shapes')
            logging.debug(
                'destination_file_path: {}'.format(destination_file_path))

            # check if directory exists
            dir_name = os.path.dirname(destination_file_path)
            logging.debug('dir_name: {}'.format(dir_name))
            if not os.path.isdir(dir_name):
                logging.warning('Directory does not exist! Creating it...')
                os.mkdir(dir_name)

            # Save animation as a json file
            save = 1
            if os.path.isfile(destination_file_path):
                self.confirm_dialog = dialogs.ConfirmDialog(
                    "destination_file_path already exists:"
                    "\n{}"
                    "\n\nDo you want to override it?"
                    .format(destination_file_path))

                override = self.confirm_dialog.exec_()
                if not override:
                    save = 0
                    logging.debug('Export cancelled by User.')

            if save:
                progress_dialog = dialogs.ProgressDialog(
                    'Saving animation data...')

                def progress_callback(
                        progress=None,
                        maximum=None,
                        label_text=None,
                        query=None):

                    if query:
                        logging.debug("querying '{}'...".format(query))
                        if query == 'progress':
                            queried_value = progress_dialog.value()
                        elif query == 'maximum':
                            queried_value = progress_dialog.maximum()
                        else:
                            raise RuntimeError(
                                'Non-valid query {}.'.format(query))

                        logging.debug(
                            "Found: '{}'...".format(queried_value))

                        return queried_value
                    else:
                        if maximum:
                            logging.debug('setting maximum...')
                            progress_dialog.setMaximum(maximum)
                        if progress:
                            logging.debug(
                                'setting progress value...{}'.format(progress))
                            progress_dialog.setValue(progress)
                        if label_text:
                            logging.debug(
                                'setting label_text value...{}'
                                .format(label_text))
                            progress_dialog.setLabelText(label_text)

                if curve_tools.export_curve_scripts(
                        items=self.selected_curves,
                        destination_file_path=destination_file_path,
                        progress_callback=progress_callback):
                    logging.debug(
                        'Successfully written animation file: \n{}...'
                        .format(destination_file_path))

    @decorators.notify_user
    def import_shape_data(self):
        """Import shape Data."""
        # Get Selected Curves
        if not self.selected_curves:
            logging.error('Please select at least one nurbs item first')
            return False

        # Ask User for Action Confirmation
        items_amount = len(self.selected_curves)
        plural = False
        if items_amount > 1:
            plural = True

        self.confirm_dialog = dialogs.ConfirmDialog(
            "Do you want to import shape data on {} selected item{}?"
            .format(items_amount, 's' * plural))
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            logging.debug('Export cancelled.')
            return False

        logging.debug(
            'Importing shape data on {} item{}...'.format(
                items_amount, 's' * plural))

        source_file_path = path_tools.get_default_file_path(
            scene_type='shapes')
        logging.debug('source_file_path: {}'.format(source_file_path))

        progress_dialog = dialogs.ProgressDialog(
            'Saving animation data...')

        def progress_callback(
                progress=None,
                maximum=None,
                label_text=None,
                query=None):

            if query:
                logging.debug("querying '{}'...".format(query))
                if query == 'progress':
                    queried_value = progress_dialog.value()
                elif query == 'maximum':
                    queried_value = progress_dialog.maximum()
                else:
                    raise RuntimeError(
                        'Non-valid query {}.'.format(query))

                logging.debug(
                    "Found: '{}'...".format(queried_value))

                return queried_value
            else:
                if maximum:
                    logging.debug('setting maximum...')
                    progress_dialog.setMaximum(maximum)
                if progress:
                    logging.debug(
                        'setting progress value...{}'.format(progress))
                    progress_dialog.setValue(progress)
                if label_text:
                    logging.debug(
                        'setting label_text value...{}'
                        .format(label_text))
                    progress_dialog.setLabelText(label_text)

        curve_tools.import_curve_scripts(
            items=self.selected_curves,
            source_file_path=source_file_path,
            progress_callback=progress_callback)
