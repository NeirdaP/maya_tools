import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt.templates import extendable_model
from supa.tools.lib.py_tools.qt.templates import smart_widgets as sw
from supa.tools.lib.py_tools.maya import xforms, selection
from supa.tools.lib.py_tools.rigging import create_placed_item, snap_items
reload(extendable_model)
reload(sw)
reload(xforms)
reload(selection)
reload(create_placed_item)
reload(snap_items)


class XformsUiModel(extendable_model.ExtendableModel):
    def __init__(self):
        super(XformsUiModel, self).__init__()
        self.ref_frame = 0
        self.scaled_frame = 1


class XformsUi(QtWidgets.QWidget):
    '''Xforms Tools'''
    def __init__(self, model=None, parent=None):

        super(XformsUi, self).__init__(parent=parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()

        h_layout = QtWidgets.QHBoxLayout()

        ref_frame_holder = sw.SmartFrameHolder(label='Ref Frame', item_type='frame')
        scaled_frame_holder = sw.SmartFrameHolder(
            label='Scaled Frame', item_type='frame')

        h_layout.addWidget(ref_frame_holder)
        h_layout.addWidget(scaled_frame_holder)
        layout.addLayout(h_layout)

        settings = (
            (self._get_scale_from_frames, 'get_scale'),
            (self._create_replace_locators, 'locator'),
            (self._constrain_matching_items, 'constraint'))
        for callback, icon in settings:
            button = sw.SmartButton(callback, icon=sw.SmartIcon(icon))
            layout.addWidget(button)

        layout.addStretch()

        self.setLayout(layout)

    def _get_scale_from_frames(self):
        '''Get scale ratio from a vertex position at two different frames'''
        self.vertex = selection.get_selected_vertices()[0]
        logging.info('self.vertex: {}'.format(self.vertex))

    def _create_replace_locators(self):
        selected_transforms = selection.get_selected_transforms()
        create_placed_item.create_replace_locators(selected_transforms)

    def _constrain_matching_items(self):
        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            logging.error('Nothing selected.')
            return False

        snap_items.snap_by_name_pattern(
            constraint=True, force_unlock=True, delete_const=False)
