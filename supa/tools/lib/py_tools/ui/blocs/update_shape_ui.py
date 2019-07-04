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


class UpdateShapeUi(QtWidgets.QGroupBox):
    def __init__(
            self, title='Update Shape', model=None, controller=None,
            parent=None):
        super(UpdateShapeUi, self).__init__(title, parent=parent)
        self.model = model
        self.controller = controller

        layout = QtWidgets.QVBoxLayout()

        buttons_layout = QtWidgets.QVBoxLayout()

        # Replace check Box ---------------------------------------------------
        replace_shape_label = QtWidgets.QLabel('Replace Shape')

        self.replace_shape_check_box = QtWidgets.QCheckBox()
        self.replace_shape_check_box.setToolTip(
            'Check if you want any previous shape to be removed during the '
            'update\nUncheck if you want to keep previous shape during the '
            'update')
        self.replace_shape_check_box.stateChanged.connect(
            self._replace_shape_check_box_state_changed)
        # ----------------------------------------------------------------------

        select_cvs_button = sw.SmartButton(self.select_cvs)

        # Update Selection's shape Button -------------------------------------
        self.update_shape_from_lib_button = QtWidgets.QPushButton(
            'Update Shape From Lib')
        self.update_shape_from_lib_button.clicked.connect(
            self._update_shape_from_lib_button_clicked)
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
        callback = self._update_shapes_from_selection
        name_parts = callback.__name__.split('_')
        nice_name = ' '.join([n.capitalize() for n in name_parts])
        update_shapes_from_last_selected_button = QtWidgets.QPushButton(
            nice_name)
        update_shapes_from_last_selected_button.clicked.connect(callback)
        update_shapes_from_last_selected_button.setToolTip(
            utils.get_tool_tip(callback))

        update_from_selected_layout.addWidget(
            update_shapes_from_last_selected_button, 1, 0)
        update_from_selected_layout.addWidget(reverse_axis_label, 0, 1)
        update_from_selected_layout.addWidget(reverse_axis_combo_box, 1, 1)
        # ----------------------------------------------------------------------

        # Update Controller's shape from vertices -----------------------------
        custom_vertices_controller_group = QtWidgets.QGroupBox(
            'Custom Vertices Controller')
        custom_vertices_controller_layout = QtWidgets.QVBoxLayout()

        load_controller_layout = QtWidgets.QHBoxLayout()
        self.controller_line = QtWidgets.QLineEdit()
        self.controller_line.setReadOnly(True)

        _load_controller_button = QtWidgets.QPushButton('<<')
        _load_controller_button.setMaximumWidth(25)
        _load_controller_button.setToolTip('Load controller to be updated')
        _load_controller_button.clicked.connect(self._load_controller)

        # Update controller's shape button ------------------------------------
        _update_controller_shape_button = QtWidgets.QPushButton(
            "Update Controller's shape")
        _update_controller_shape_button.setToolTip(
            "Update given item's shape with a new shape generated from "
            "selected vertices")
        _update_controller_shape_button.clicked.connect(
            self._update_controller_shape)
        # ----------------------------------------------------------------------

        load_controller_layout.addWidget(self.controller_line)
        load_controller_layout.addWidget(_load_controller_button)

        custom_vertices_controller_layout.addLayout(load_controller_layout)
        custom_vertices_controller_layout.addWidget(
            _update_controller_shape_button)

        custom_vertices_controller_group.setLayout(
            custom_vertices_controller_layout)
        # ----------------------------------------------------------------------

        # Add locator shape to selection Button -------------------------------
        locator_icon_path = ressources_manager.get_icon_path('locator')
        locator_pixmap = QtGui.QPixmap(locator_icon_path)
        locator_icon = QtGui.QIcon(locator_pixmap)
        add_locator_shape_to_selection_button = QtWidgets.QPushButton(
            locator_icon, "Add locator shape to selection")
        add_locator_shape_to_selection_button.clicked.connect(
            self._add_locator_shape_to_selection_button_clicked)
        # ----------------------------------------------------------------------

        replace_shape_layout = QtWidgets.QHBoxLayout()
        shape_options_layout = QtWidgets.QHBoxLayout()
        replace_shape_layout.addWidget(self.replace_shape_check_box)
        replace_shape_layout.addWidget(replace_shape_label)
        replace_shape_layout.addStretch()
        replace_shape_layout.addWidget(select_cvs_button)

        buttons_layout.addWidget(self.update_shape_from_lib_button)
        buttons_layout.addLayout(update_from_selected_layout)
        buttons_layout.addWidget(add_locator_shape_to_selection_button)

        shape_options_layout.addLayout(replace_shape_layout)

        layout.addLayout(shape_options_layout)
        layout.addLayout(buttons_layout)
        layout.addWidget(custom_vertices_controller_group)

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

    def _update_shape_from_lib_button_clicked(self):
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

    def _update_shapes_from_selection(self):
        '''
        Update Selected items' shapes from the last item's shape
        '''
        logger = logging.getLogger('_update_shapes_from_selection')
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

    def _update_controller_shape(self):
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
