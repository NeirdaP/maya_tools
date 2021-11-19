from smks_core.utils.python import logging_tools
from qtpy import QtWidgets
from supa.lib.py_tools.qt import extendable_model
from supa.lib.py_tools.qt import smart_widgets as sw, holders
from smks_core.utils.maya import selection
from smks_core.rigging import create_placed_item, snap_items
from smks_core.rigging import scale_tools

LOGGER = logging_tools.get_smks_core_logger()


class XformsUiModel(extendable_model.ExtendableModel):
    def __init__(self):
        super(XformsUiModel, self).__init__()
        self.ref_frame = 1.0
        self.scaled_frame = 2.0
        self.center_item = ''


class XformsUi(QtWidgets.QWidget):
    '''Xforms Tools'''
    def __init__(self, controller, *args, **kwargs):

        super(XformsUi, self).__init__(*args, **kwargs)
        self.controller = controller
        self.model = self.controller.model

        layout = QtWidgets.QVBoxLayout()

        v_layout = QtWidgets.QVBoxLayout()

        LOGGER.debug('Creating ref_frame_holder')
        LOGGER.debug('self.model.ref_frame: {}'.format(self.model.ref_frame))
        self.ref_frame_holder = holders.SmartHolder(
            label='Ref Frame', item_type='frame',
            callback=self.update_ref_frame)

        LOGGER.debug('Creating scaled_frame_holder')
        self.scaled_frame_holder = holders.SmartHolder(
            label='Scaled Frame', item_type='frame',
            callback=self.update_scaled_frame)

        LOGGER.debug('Creating center_item_holder')
        self.center_item_holder = holders.SmartHolder(
            label='Center item', item_type='transform',
            callback=self.update_center_item)

        v_layout.addWidget(self.ref_frame_holder)
        v_layout.addWidget(self.scaled_frame_holder)
        v_layout.addWidget(self.center_item_holder)
        layout.addLayout(v_layout)

        settings = (
            (self._get_scale_from_frames, 'get_scale'),
            (self._create_replace_locators, 'locator'),
            (self._constrain_matching_items, 'constraint'))
        for callback, icon in settings:
            button = sw.SmartButton(callback, icon=sw.SmartIcon(icon))
            layout.addWidget(button)

        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    @property
    def ref_frame(self):
        return self.ref_frame_holder.get()

    @property
    def scaled_frame(self):
        return self.scaled_frame_holder.get()

    @property
    def center_item(self):
        return self.center_item_holder.get()

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    @property
    def selected_vertices(self):
        return selection.get_selected_vertices()

    def update_ref_frame(self):
        self.model.ref_frame = self.ref_frame
        LOGGER.debug(
            'self.model.ref_frame: {}'.format(self.model.ref_frame))

    def update_scaled_frame(self):
        self.model.scaled_frame = self.scaled_frame
        LOGGER.debug(
            'self.model.scaled_frame: {}'.format(self.model.scaled_frame))

    def update_center_item(self):
        self.model.center_item = self.center_item
        LOGGER.debug(
            'self.model.center_item: {}'.format(self.model.center_item))

    def _initialize(self):
        self.ref_frame_holder.set(self.model.ref_frame)
        self.scaled_frame_holder.set(self.model.scaled_frame)
        LOGGER.debug(
            'self.model.center_item: {}'.format(self.model.center_item))
        self.center_item_holder.set(self.model.center_item)

    def _get_scale_from_frames(self):
        """Get scale ratio from a vertex position at two different frames."""
        if not self.selected_vertices:
            LOGGER.error('Select vertices first.')
            return False
        vertex = self.selected_vertices[0]
        LOGGER.debug('vertex: {}'.format(vertex))
        scale_tools.get_scale_from_frames(
            vertex,
            self.model.ref_frame,
            self.model.scaled_frame,
            self.model.center_item)

    def _create_replace_locators(self):
        create_placed_item.create_replace_locators(self.selected_transforms)

    def _constrain_matching_items(self):
        if not self.selected_transforms:
            raise RuntimeError('Nothing selected.')
        snap_items.snap_by_name_pattern(
            constraint=True, force_unlock=True, delete_const=False)
