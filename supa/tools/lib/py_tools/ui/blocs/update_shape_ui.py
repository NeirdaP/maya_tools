import logging
import maya.utils
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection, shapes
from supa.tools.lib.py_tools.rigging import update_item_shape
from supa.tools.lib.py_tools.rigging import curve_tools, create
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt.templates import extendable_model, smart_widgets as sw
from supa.tools.lib.py_tools.qt.templates import smart_widgets as sw
from supa.tools.lib.py_tools.qt.tools import utils


reload(selection)
reload(shapes)
reload(update_item_shape)
reload(curve_tools)
reload(create)
reload(ressources_manager)
reload(extendable_model)
reload(sw)
reload(utils)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
handler = maya.utils.MayaGuiLogHandler()
formatter = logging.Formatter("%(asctime)s %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)


class UpdateShapeUiModel(extendable_model.ExtendableModel):
    def __init__(self):
        super(UpdateShapeUiModel, self).__init__()
        self.replace_shape = 2


class UpdateShapeUi(QtWidgets.QWidget):
    '''Update (add/replace) selected item's shape'''
    def __init__(
            self, model=None, controller=None,
            parent=None):
        super(UpdateShapeUi, self).__init__(parent=parent)
        self.model = model
        self.controller = controller

        layout = QtWidgets.QVBoxLayout()

        update_shape_group_box = QtWidgets.QGroupBox('Update Shape')

        update_shape_layout = QtWidgets.QVBoxLayout()

        # Replace check Box ---------------------------------------------------
        replace_shape_label = QtWidgets.QLabel('Replace Shape')

        self.replace_shape_check_box = QtWidgets.QCheckBox()
        self.replace_shape_check_box.setToolTip(
            'Check if you want any previous shape to be removed during the '
            'update\nUncheck if you want to keep previous shape during the '
            'update')
        self.replace_shape_check_box.stateChanged.connect(
            self._replace_shape_check_box_state_changed)

        replace_shape_layout = QtWidgets.QHBoxLayout()
        replace_shape_layout.addWidget(self.replace_shape_check_box)
        replace_shape_layout.addWidget(replace_shape_label)
        replace_shape_layout.addStretch()
        # ----------------------------------------------------------------------

        # From options Layout -------------------------------------------------
        from_options_layout = QtWidgets.QHBoxLayout()

        self.controller_holder = sw.SmartHolder(
            icon='target', item_type='controller')
        buttons = []
        settings = (
            (self._from_shape_preset, 'switch'),
            (self._from_last_selected_item, 'switch'),
            (self._from_selected_vertices, 'switch'))
        for callback, icon in settings:
            buttons.append(sw.SmartButton(callback, icon=sw.SmartIcon(icon)))
        _from_shape_preset_button = buttons[0]
        _from_last_selected_item_button= buttons[1]
        _from_selected_vertices_button = buttons[2]
        settings = (
            (_from_shape_preset_button, _from_last_selected_item_button),
            (self.controller_holder, _from_selected_vertices_button))
        for widgets in settings:
            group_box = QtWidgets.QWidget()
            group_layout = QtWidgets.QVBoxLayout()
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

        # Update Selection's shape Button -------------------------------------
        self.update_shape_from_lib_button = sw.SmartButton(
            self._from_shape_preset)
        # ----------------------------------------------------------------------

        # Update from Selected ------------------------------------------------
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

        update_from_selected_layout = QtWidgets.QGridLayout()

        # Update Shapes From Selection
        update_from_selected_layout.addWidget(reverse_axis_label, 0, 1)
        update_from_selected_layout.addWidget(reverse_axis_combo_box, 1, 1)
        # ----------------------------------------------------------------------

        layout.addStretch()
        self.setLayout(layout)

        self._initialize()

    # Private methods #########################################################
    def _initialize(self):
        self._update_replace_shape_check_box()
        selection.track_select_order()

    def _update_replace_shape_check_box(self):
        logger = logging.getLogger('_update_replace_shape_check_box')
        logger.setLevel(logging.INFO)
        logger.debug(
            "setting self.model.replace_shape to {}"
            .format(self.model.replace_shape))
        self.replace_shape_check_box.setChecked(
            self.model.replace_shape)

    def _replace_shape_check_box_state_changed(self, state):
        self.model.replace_shape = state
        logger.debug(
            "self.model.replace_shape: {}".format(self.model.replace_shape))

    def _from_shape_preset(self):
        '''Use selected shape preset to update selected transforms' shape'''
        selected_items = selection.get_selected_items()
        # ref_shape_item = curve_tools.build_curve(
        #     {self.model.selected_shape: self.model.shapes_dicts},
        #     direction=self.model.shape_direction)

        ref_shape_item = create.create_preset_curve(
            shape_preset=self.model.shape_preset,
            transform_type=self.model.transform_type,
            shape_direction=self.model.shape_direction,
            scale=(1,)*3,
            name='new_preset_curve#')
        update_item_shape.add_shape_to_items(
            selected_items, ref_shape_item,
            replace_shape=self.model.replace_shape)
        selection.select_items(selected_items, replace=True)

    def _reverse_axis_combo_box_current_index_changed(self, axis):
        logger = logging.getLogger(
            '_reverse_axis_combo_box_current_index_changed')

        if axis == 'X':
            self.model.shape_scale = (-1, 1, 1)
        elif axis == 'Y':
            self.model.shape_scale = (1, -1, 1)
        elif axis == 'Z':
            self.model.shape_scale = (1, 1, -1)
        else:
            self.model.shape_scale = (1, 1, 1)
        logger.debug(
            'self.model.shape_scale: {}'.format(self.model.shape_scale))

    def _from_last_selected_item(self):
        '''
        Update Selected items' shapes from the last item's shape
        '''
        logger = logging.getLogger('_from_last_selected_item')
        logger.setLevel(logging.DEBUG)

        logger.debug('Updating shapes...')
        selected_items = selection.get_selected_items()
        if not selected_items:
            logger.error('Select at least one item first.')
            return False
        items = selected_items
        shape_ref_item = selected_items[-1]
        if len(selected_items) > 1:
            items = selected_items[:-1]

        logger.debug('items: {}'.format(items))
        logger.debug('shape_ref_item: {}'.format(shape_ref_item))
        update_item_shape.update_items_shape(
            items, shape_ref_item, replace_shape=self.model.replace_shape,
            scale=self.model.shape_scale)

    def _load_controller(self):
        selected_items = selection.get_selected_transforms()
        if selected_items:
            self.controller = selected_items[0]
            self.controller_line.setText(self.controller)
            logger.debug('self.controller: {}'.format(self.controller))

    def _from_selected_vertices(self):
        vtx = selection.get_selected_items(os=True, fl=True)
        curve_tools.curve_from_vertices(
            transform_ref=self.controller, components_selection=vtx,
            delete_original_shapes=self.model.replace_shape)

    def _update_update_shape_from_lib_button_label(self, message=None):
        logger = logging.getLogger(
            '_update_update_shape_from_lib_button_label')
        logger.setLevel(logging.INFO)

        if message:
            logger.info(message)
        icon_path = ressources_manager.get_icon_path(self.model.selected_shape)

        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)
        buttons = (
            (self.update_shape_from_lib_button, 's'),)
        for button, plural in buttons:
            button.setText(
                "Update Controllers with '{}' shape".format(
                    self.model.selected_shape, plural))
            button.setIcon(icon)

    def _add_locator_shape_to_selection_button_clicked(self):
        logger = logging.getLogger(
            '_add_locator_shape_to_selection_button_clicked')
        logger.debug('start...')
        selected_transforms = selection.get_selected_transforms()
        if not selected_transforms:
            logger.error('Please select transforms first.')
            return False
        shapes.add_locator_shape_to_items(selected_transforms)
        return True

    def select_cvs(self):
        selected_items = selection.get_selected_items()
        atomic_components = shapes.get_atomic_components(selected_items)
        selection.select_items(atomic_components)

    # Public methods ##########################################################
    def set_a_shape_manager_ui(self):
        logger = logging.getLogger('set_a_shape_manager_ui')
        logger.setLevel(logging.INFO)

        if self.model.item_type_ui:
            logger.debug(
                'self.model.item_type_ui: {}'.format(self.model.item_type_ui))
            logger.debug(
                'Asking controller {} to register'.format(self.controller))

            self.controller.register(
                publisher=self.model.shape_manager_ui,
                subscriber=self,
                event='Shape Type Changed',
                callback=self._update_update_shape_from_lib_button_label)
            self.model.shape_manager_ui.initialize()
