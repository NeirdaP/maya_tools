import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt.templates import extendable_model
from supa.tools.lib.py_tools.qt.templates import smart_widgets as sw, holders
from supa.tools.lib.py_tools.maya import xforms, selection
from supa.tools.lib.py_tools.rigging import create_placed_item, snap_items
from supa.tools.lib.py_tools.rigging import scale_tools

reload(extendable_model)
reload(sw)
reload(holders)
reload(xforms)
reload(selection)
reload(create_placed_item)
reload(snap_items)
reload(scale_tools)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.DEBUG)


class XformsUiModel(extendable_model.ExtendableModel):
    def __init__(self):
        super(XformsUiModel, self).__init__()
        self.ref_frame = 0
        self.scaled_frame = 1
        self.center_item = 'plop'


class XformsUi(QtWidgets.QWidget):
    '''Xforms Tools'''
    def __init__(self, model=None, parent=None):

        super(XformsUi, self).__init__(parent=parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        v_layout = QtWidgets.QVBoxLayout()

        logging.info('Creating ref_frame_holder')
        logging.info('self.model.ref_frame: {}'.format(self.model.ref_frame))
        self.ref_frame_holder = holders.SmartFrameHolder(
            label='Ref Frame',
            item_type='frame',
            # model_holder=self.model.ref_frame
        )
        self.ref_frame_holder.button.clicked.connect(self.update_ref_frame)

        logging.info('Creating scaled_frame_holder')
        self.scaled_frame_holder = holders.SmartFrameHolder(
            label='Scaled Frame',
            item_type='frame',
            # model_holder=self.model.scaled_frame
        )
        self.scaled_frame_holder.button.clicked.connect(self.update_scaled_frame)

        logging.info('Creating center_item_holder')
        self.center_item_holder = holders.SmartHolder(
            label='Center item',
            item_type='transform',
            # model_holder=self.model.center_item
        )
        self.center_item_holder.button.clicked.connect(self.update_center_item)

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

    def update_ref_frame(self):
        self.ref_frame_holder.clicked()
        self.model.ref_frame = self.ref_frame_holder.get()
        logging.info(
            'self.model.ref_frame: {}'.format(self.model.ref_frame))

    def update_scaled_frame(self):
        self.scaled_frame_holder.clicked()
        self.model.scaled_frame = self.scaled_frame_holder.get()
        logging.info(
            'self.model.scaled_frame: {}'.format(self.model.scaled_frame))

    def update_center_item(self):
        self.center_item_holder.clicked()
        self.model.center_item = self.center_item_holder.get()
        logging.info(
            'self.model.center_item: {}'.format(self.model.center_item))

    def _initialize(self):
        self.ref_frame_holder.set(self.model.ref_frame)
        self.scaled_frame_holder.set(self.model.scaled_frame)
        self.center_item_holder.set(self.model.center_item)

    def _get_scale_from_frames(self):
        '''Get scale ratio from a vertex position at two different frames'''
        selected_vertices = selection.get_selected_vertices()
        if not selected_vertices:
            logging.error('Select vertices first.')
            return False
        vertex = selected_vertices[0]
        logging.info('vertex: {}'.format(vertex))
        scale_tools.get_scale_from_frames(
            vertex,
            self.model.ref_frame,
            self.model.scaled_frame,
            self.model.center_item)


    def _create_replace_locators(self):
        selected_transforms = selection.get_selected_transforms()
        create_placed_item.create_replace_locators(selected_transforms)

    def _constrain_matching_items(self):
        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            LOGGER.error('Nothing selected.')
            return False

        snap_items.snap_by_name_pattern(
            constraint=True, force_unlock=True, delete_const=False)
