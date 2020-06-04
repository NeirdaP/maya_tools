"""UVs UI module."""
import logging
from qtpy import QtWidgets
from smks_core.utils.maya import selection, uvs, shapes
from supa.tools.lib.py_tools.qt import decorators, dockable_ui, holders
from supa.tools.lib.py_tools.qt import smart_widgets as sw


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


class ShapeSelector(QtWidgets.QWidget):
    def __init__(self, item_type, *args, **kwargs):
        super(ShapeSelector, self).__init__(*args, **kwargs)
        layout = QtWidgets.QVBoxLayout()

        self.transform_holder = holders.SmartHolder(
            label='{} item'.format(item_type),
            # icon=None,
            item_type='transform',
            callback=self._update_shapes,
        )
        self.shapes_combo_box = QtWidgets.QComboBox()

        layout.addWidget(self.transform_holder)
        layout.addWidget(self.shapes_combo_box)

        self.setLayout(layout)

    @property
    def transform(self):
        return self.transform_holder.get()

    @property
    def shapes(self):
        return shapes.get_shapes(self.transform)

    @property
    def selected_shape(self):
        return self.shapes_combo_box.currentText()

    def _update_shapes(self):
        self.shapes_combo_box.clear()
        self.shapes_combo_box.addItems(self.shapes)


class UvUi(dockable_ui.DockableUi):

    ui_name = 'UVs Ui'

    def __init__(self, model):
        super(UvUi, self).__init__()

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        combo_boxes_layout = QtWidgets.QGridLayout()
        sample_space_label = QtWidgets.QLabel('Sample Space')

        self.sample_space_combo_box = QtWidgets.QComboBox()
        self.sample_space_combo_box.addItems(self.model.sample_spaces)

        transfert_uvs_label = QtWidgets.QLabel('Transfer UVs')
        self.transfer_uvs_combo_box = QtWidgets.QComboBox()
        self.transfer_uvs_combo_box.addItems(self.model.uv_transfert_modes)

        combo_boxes_layout.addWidget(sample_space_label, 0, 0)
        combo_boxes_layout.addWidget(self.sample_space_combo_box, 0, 1)
        combo_boxes_layout.addWidget(transfert_uvs_label, 1, 0)
        combo_boxes_layout.addWidget(self.transfer_uvs_combo_box, 1, 1)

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

        check_boxes_layout.addWidget(self.del_history_check_box)
        check_boxes_layout.addWidget(self.re_lock_check_box)

        holders_layout = QtWidgets.QHBoxLayout()

        self.source_item_holder = ShapeSelector('source')
        self.dest_item_holder = ShapeSelector('destination')

        holders_layout.addWidget(self.source_item_holder)
        holders_layout.addWidget(self.dest_item_holder)

        button = sw.SmartButton(callback=self._transfer_uvs)

        layout.addLayout(combo_boxes_layout)
        layout.addLayout(check_boxes_layout)
        layout.addLayout(holders_layout)
        layout.addWidget(button)

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.sample_space_combo_box.setCurrentIndex(self.model.sample_space)
        self.transfer_uvs_combo_box.setCurrentIndex(
            self.model.uv_transfert_mode)
        self.del_history_check_box.setChecked(self.model.delete_history)
        self.re_lock_check_box.setChecked(self.model.re_lock)
        selection.track_select_order()

    @property
    def sample_space(self):
        # return self.sample_space_combo_box.currentIndex()
        return self.model.sample_space_code.get(
            self.sample_space_combo_box.currentText())

    @property
    def transfer_uvs(self):
        return self.transfer_uvs_combo_box.currentIndex()

    @property
    def delete_history(self):
        return self.del_history_check_box.isChecked()

    @property
    def selected_items(self):
        return selection.get_selected_deformables(orderedSelection=True)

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
    def _transfer_uvs(self):
        """
        Transfer UVs from first selected item to evey other selected item.
        """
        logging.info('transferring uvs...')
        logging.info('source_geometry: {}'.format(self.source_geometry))
        logging.info('destination_geometries: {}'.format(
            self.destination_geometries))
        logging.info('sample_space: {}'.format(self.sample_space))
        logging.info('transfer_uvs: {}'.format(self.transfer_uvs))
        logging.info('delete_history: {}'.format(self.delete_history))
        logging.info('re-lock: {}'.format(self.re_lock))
        uvs.transferUV(
            source_msh=self.source_geometry,
            dest_meshes=self.destination_geometries,
            transferUVs=self.transfer_uvs,
            sample_space=self.sample_space,
            delete_history=self.delete_history,
            relock=self.re_lock)
