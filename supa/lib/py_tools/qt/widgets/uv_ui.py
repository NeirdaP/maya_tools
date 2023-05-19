"""UVs UI module."""
from smks_core.logging import LOGGER
from qtpy import QtWidgets
from smks_core.utils.maya import exceptions
from smks_core.utils.maya import selection
from smks_core.utils.maya import shapes
from smks_core.utils.maya import uvs
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import holders
from supa.lib.py_tools.qt import smart_widgets as sw



class UvUiModel(object):
    def __init__(self):
        self.sample_spaces = (
            'World', 'Local', 'UV', 'Component', 'Topology')
        self.uv_transfert_modes = ('None', 'Single', 'All')
        self.sample_space_code = {
            'World': 0,
            'Local': 1,
            'Component': 4,
            'Topology': 5,
        }

        self._default_sample_space = 0
        self._default_uv_transfert_mode = 1
        self._default_delete_history = True
        self._default_re_lock = False

        self._sample_space = None
        self._uv_transfert_mode = None
        self._delete_history = None
        self._re_lock = None

    @property
    def sample_space(self):
        if self._sample_space is None:
            return self._default_sample_space
        else:
            return self._sample_space

    @property
    def uv_transfert_mode(self):
        if self._uv_transfert_mode is None:
            return self._default_uv_transfert_mode
        else:
            return self._uv_transfert_mode

    @property
    def delete_history(self):
        if self._delete_history is None:
            return self._default_delete_history
        else:
            return self._delete_history

    @property
    def re_lock(self):
        if self._re_lock is None:
            return self._default_re_lock
        else:
            return self._re_lock


class ShapeSelector(QtWidgets.QGroupBox):
    def __init__(self, item_type, *args, **kwargs):
        super(ShapeSelector, self).__init__(
            '{} Item'.format(item_type.capitalize()), *args, **kwargs)
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(2, 2, 2, 2)

        self.transform_holder = holders.SmartHolder(
            # label='{} item'.format(item_type),
            icon='select',
            item_type='transform',
            callback=self._update_shapes,
        )
        self.shapes_combo_box = QtWidgets.QComboBox()
        self.shapes_combo_box.currentIndexChanged.connect(self._select_shape)

        for widget in (self.transform_holder, self.shapes_combo_box):
            layout.addWidget(widget)

        self.setLayout(layout)

    @property
    def transform(self):
        return self.transform_holder.get()

    @property
    def shapes(self):
        return shapes.get_shapes(self.transform)

    @property
    def shapes_short(self):
        return [_.split('|')[-1] for _ in self.shapes]

    @property
    def selected_shape(self):
        selected_shape = self.shapes[self.shapes_combo_box.currentIndex()]
        LOGGER.debug('selected_shape: {}'.format(selected_shape))
        return selected_shape

    def _update_shapes(self):
        self.shapes_combo_box.clear()
        self.shapes_combo_box.addItems(self.shapes_short)

    def _select_shape(self):
        selection.select_items([self.selected_shape, ])


class UvUi(MayaDockableDialog):

    ui_name = 'UVs Ui'

    def __init__(self, model):
        super(UvUi, self).__init__()
        self.setWindowIcon(sw.SmartIcon('uv'))
        self.model = model
        self.controller = UvUiModel()

        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(5)

        # # Source Dest Holders
        # holders_layout = QtWidgets.QHBoxLayout()
        # self.source_item_holder = ShapeSelector('source')
        # self.dest_item_holder = ShapeSelector('destination')
        # holders_layout.addWidget(self.source_item_holder)
        # holders_layout.addWidget(self.dest_item_holder)

        # Options
        options_group_box = QtWidgets.QGroupBox('Options')
        options_layout = QtWidgets.QVBoxLayout()
        options_layout.setContentsMargins(0, 0, 0, 0)

        combo_boxes_layout = QtWidgets.QGridLayout()
        combo_boxes = []
        for col, label_name in enumerate(['Sample Space', 'Transfer UVs']):
            sub_layout = QtWidgets.QHBoxLayout()
            label = QtWidgets.QLabel(label_name)
            combo_box = QtWidgets.QComboBox()
            sub_layout.addStretch()
            sub_layout.addWidget(label)
            sub_layout.addWidget(combo_box)
            sub_layout.addStretch()
            combo_boxes_layout.addLayout(sub_layout, 0, col)
            combo_boxes.append(combo_box)

        self.sample_space_combo_box, self.transfer_uvs_combo_box = combo_boxes

        self.sample_space_combo_box.addItems(self.controller.sample_spaces)
        self.transfer_uvs_combo_box.addItems(self.controller.uv_transfert_modes)

        check_boxes_layout = QtWidgets.QHBoxLayout()
        self.del_history_check_box = QtWidgets.QCheckBox('delete_history')
        self.del_history_check_box.setToolTip(
            'Check this box to automatically delete the tranferAttribute node '
            'and allow to delete the source mesh and optimize performances.')
        self.re_lock_check_box = QtWidgets.QCheckBox('Re-Lock')
        self.re_lock_check_box.setToolTip(
            'Locked nodes will be automatically unlocked when necessary. Check'
            ' this box if you want them to get automatically re-locked '
            'afterwards.')
        check_boxes_layout.addStretch()
        check_boxes_layout.addWidget(self.del_history_check_box)
        check_boxes_layout.addWidget(self.re_lock_check_box)
        check_boxes_layout.addStretch()

        options_layout.addLayout(combo_boxes_layout)
        options_layout.addLayout(check_boxes_layout)

        options_group_box.setLayout(options_layout)

        buttons_layout = QtWidgets.QHBoxLayout()
        for callback in (self._get_ghost_shapes, self._transfer_uvs):
            button = sw.SmartButton(callback=callback)
            buttons_layout.addWidget(button)

        # layout.addLayout(holders_layout)
        layout.addWidget(options_group_box)
        layout.addLayout(buttons_layout)

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.sample_space_combo_box.setCurrentIndex(self.controller.sample_space)
        self.transfer_uvs_combo_box.setCurrentIndex(
            self.controller.uv_transfert_mode)
        self.del_history_check_box.setChecked(self.controller.delete_history)
        self.re_lock_check_box.setChecked(self.controller.re_lock)
        selection.track_select_order()

    @property
    def sample_space(self):
        # return self.sample_space_combo_box.currentIndex()
        return self.controller.sample_space_code.get(
            self.sample_space_combo_box.currentText())

    @property
    def transfer_uvs(self):
        return self.transfer_uvs_combo_box.currentIndex()

    @property
    def delete_history(self):
        return self.del_history_check_box.isChecked()

    @property
    def selected_items(self):
        return selection.get_selected_deformables(ordered_selection=True)

    @property
    def source_geometry(self):
        if not self.selected_items:
            raise RuntimeError(
                'Unable to get source geometry from selection.'
                '\nPlease select at least 2 mappable items.')
        return self.selected_items[0]

    @property
    def destination_geometries(self):
        if not self.selected_items:
            raise RuntimeError(
                'Unable to get destination geometry from selection.'
                '\nPlease select at least 2 mappable items.')
        if len(self.selected_items) < 2:
            raise RuntimeError(
                'Unable to get destination geometry from selection.'
                '\nPlease select at least 2 mappable items.')
        return self.selected_items[1:]

    @property
    def re_lock(self):
        return self.re_lock_check_box.isChecked()

    def load_source_item(self):
        """Load Source Item."""
        pass

    def load_dest_item(self):
        """Load Dest Item."""
        pass

    @decorators.notify_user
    def _get_ghost_shapes(self):
        ghost_shapes = shapes.get_ghost_shapes(
            selection.get_selected_deformables())
        selection.select_items(ghost_shapes)

    @decorators.notify_user
    def _transfer_uvs(self):
        """
        Transfer UVs from first selected item to evey other selected item.
        """
        LOGGER.debug('transferring uvs...')
        LOGGER.debug('source_geometry: {}'.format(self.source_geometry))
        LOGGER.debug('destination_geometries: {}'.format(
            self.destination_geometries))
        LOGGER.debug('sample_space: {}'.format(self.sample_space))
        LOGGER.debug('transfer_uvs: {}'.format(self.transfer_uvs))
        LOGGER.debug('delete_history: {}'.format(self.delete_history))
        LOGGER.debug('re-lock: {}'.format(self.re_lock))

        # uvs.check_source_shapes(self.source_geometry)
        # Get Source Shape
        try:
            source_shape = uvs.get_valid_source_shape(self.source_geometry)
        except exceptions.TooManyShapesError as e:
            self._choice_dialog = smart_dialogs.ChoiceDialog(
                message=e.message, items=e.shapes)
            if self._choice_dialog.exec_():
                source_shape = self._choice_dialog.user_choice
                LOGGER.info('source_shape: {}'.format(source_shape))

        # Get Destination Shapes
        destination_shapes = []
        for dest_msh in self.destination_geometries:
            try:
                destination_shape = uvs.get_valid_dest_shape(dest_msh)
                destination_shapes.append(destination_shape)
            except exceptions.TooManyShapesError as e:
                self._choice_dialog = smart_dialogs.ChoiceDialog(
                    message=e.message, items=e.shapes)
                if self._choice_dialog.exec_():
                    destination_shape = self._choice_dialog.user_choice
                    LOGGER.info('destination_shape: {}'.format(
                        destination_shape))
                    destination_shapes.append(destination_shape)
                    # uvs.check_destination_shapes(dest_msh)

        uvs.transferUV(
            source_transform=source_shape,
            dest_transforms=destination_shapes,
            transferUVs=self.transfer_uvs,
            sample_space=self.sample_space,
            delete_history=self.delete_history,
            relock=self.re_lock)

    @decorators.notify_user
    def _import_uvs(self):
        pass

    @decorators.notify_user
    def _export_uvs(self):
        pass
