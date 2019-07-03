import logging
from qtpy import QtWidgets, QtGui, QtCore
from supa.tools.lib.py_tools.qt.templates import dockable_ui, smart_widgets as sw
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt.tools import utils
from supa.tools.lib.py_tools.qt.templates import type_combo_box, axis_combo_box
from supa.tools.lib.py_tools.ui.blocs import create_from_loops_ui, rivets_ui
from supa.tools.lib.py_tools.ui.blocs import rig_wheel_ui, constraint_switch_ui
from supa.tools.lib.py_tools.ui.blocs import snap_items_ui, create_nulls_ui
from supa.tools.lib.py_tools.ui.blocs import update_shape_ui
from supa.tools.lib.py_tools.ui import skinning_widget

reload(dockable_ui)
reload(sw)
reload(ressources_manager)
reload(utils)
reload(type_combo_box)
reload(axis_combo_box)
reload(create_from_loops_ui)
reload(rivets_ui)
reload(rig_wheel_ui)
reload(constraint_switch_ui)
reload(snap_items_ui)
reload(create_nulls_ui)
reload(skinning_widget)
reload(update_shape_ui)

SPACE = ' ' * 4
LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.DEBUG)


class View(dockable_ui.DockableUi):
    ui_name = 'Rigging_Panel'

    @staticmethod
    def get_new_icon(icon_name):
        logger = logging.getLogger('get_new_icon')
        logger.setLevel(logging.INFO)
        logger.debug('looking for icon {}...'.format(icon_name))
        icon_path = ressources_manager.get_icon_path(icon_name)
        logger.debug('{}icon_path: {}'.format(SPACE, icon_path))
        if not icon_path:
            return None
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)
        logger.debug('{}returning: {}'.format(SPACE * 2, icon))
        return icon

    def __init__(self, controller, model, parent=None):
        super(View, self).__init__(parent=parent)

        logger = logging.getLogger('__init__')
        logger.setLevel(logging.DEBUG)

        self.controller = controller

        # Update Model --------------------------------------------------------
        self.model = model
        extra_models = (
            create_from_loops_ui.GenerateFromLoopsModel(),
            rivets_ui.RivetsUiModel(),
            rig_wheel_ui.RigWheelModel(),
            constraint_switch_ui.ConstraintSwitchModel(),
            snap_items_ui.SnapItemsUiModel(),
            skinning_widget.SkinningWidgetModel(),
            update_shape_ui.UpdateShapeUiModel(),
        )
        for extra_model in extra_models:
            self.model.extend_model(extra_model)
        # ----------------------------------------------------------------------

        # Qt ##################################################################

        self.setWindowIcon(self.get_new_icon('gears'))

        layout = QtWidgets.QVBoxLayout()

        tab = QtWidgets.QTabWidget()

        create_widget = QtWidgets.QWidget()

        create_layout = QtWidgets.QVBoxLayout()

        # Combo Boxes ---------------------------------------------------------
        combo_boxes_layout = QtWidgets.QHBoxLayout()
        self.hideable_widgets = []
        hideable_class = (
            type_combo_box.ShapePresetComboBox,
            axis_combo_box.ShapeDirectionComboBox,)
        settings = (
            (
                type_combo_box.TransformTypeComboBox,
                self.transform_type_activated
            ),
            (
                type_combo_box.ShapeTypeComboBox,
                self.shape_type_activated
            ),
            (
                type_combo_box.ShapePresetComboBox,
                self.shape_preset_activated
            ),
            (
                axis_combo_box.ShapeDirectionComboBox,
                self.shape_direction_activated
            ),
        )
        combo_boxes = []
        for combo_box_class, callback in settings:
            v_layout = QtWidgets.QVBoxLayout()

            label = QtWidgets.QLabel(combo_box_class.__doc__.strip())
            label.setAlignment(QtCore.Qt.AlignCenter)

            combo_box = combo_box_class()
            combo_box.activated.connect(callback)
            combo_box.setToolTip(utils.get_tool_tip(callback))

            if combo_box_class in hideable_class:
                self.hideable_widgets.append(label)
                self.hideable_widgets.append(combo_box)

            v_layout.addWidget(label)
            v_layout.addWidget(combo_box)
            v_layout.addStretch()

            combo_boxes_layout.addLayout(v_layout)

            combo_boxes.append(combo_box)
        self.transform_type_combo_box = combo_boxes[0]
        self.shape_type_combo_box = combo_boxes[1]
        self.shape_preset_combo_box = combo_boxes[2]
        self.shape_direction_combo_box = combo_boxes[3]

        combo_boxes_layout.addStretch()
        # ----------------------------------------------------------------------

        # Buttons --------------------------------------------------------------
        buttons_layout = QtWidgets.QGridLayout()
        settings = (
            (self.create, 10, True),
            (self.controller.set_color, 0, False),
            (self.controller.resize, 0, False),
        )
        for column, (callback, stretch_value, label) in enumerate(settings):
            button = sw.SmartButton(callback, smart_icon=True, label=label)
            buttons_layout.addWidget(button, 0, column)
            buttons_layout.setColumnStretch(column, stretch_value)
        # ----------------------------------------------------------------------

        # Features ------------------------------------------------------------
        create_tab = QtWidgets.QTabWidget()
        feature_settings = (
            (create_nulls_ui.CreateNullsUi, 'null'),
            (create_from_loops_ui.CreateFromLoopsUi, 'create_from_loops'),
            (rivets_ui.RivetsUi, 'rivet'),
            (rig_wheel_ui.RigWheelUi, 'wheel'),
            (constraint_switch_ui.ConstraintSwitchUi, 'switch'),
            (snap_items_ui.SnapItemsUi, 'magnet'),
            (update_shape_ui.UpdateShapeUi, 'shape_tools'),
        )
        for i, (feature, icon_name) in enumerate(feature_settings):
            widget = feature(model=self.model)
            label = utils.get_tool_tip(feature)
            logger.debug('{}icon_name: {}'.format(SPACE * 2, icon_name))
            icon = sw.SmartIcon(icon_name)
            logger.debug('{}widget: {}'.format(SPACE * 3, widget))
            logger.debug('{}icon: {}'.format(SPACE * 3, icon))
            logger.debug('{}icon_name: {}'.format(SPACE * 3, icon_name))
            create_tab.addTab(widget, icon, '')
            create_tab.setTabToolTip(i, utils.get_tool_tip(widget))

            # create_tab.addTab(widget, label)
        # ----------------------------------------------------------------------

        create_layout.addLayout(combo_boxes_layout)
        create_layout.addLayout(buttons_layout)
        create_layout.addWidget(create_tab)
        create_layout.addStretch(100)

        create_widget.setLayout(create_layout)

        tab.addTab(create_widget, 'Create')
        ########################################################################

        # Skin Tab #############################################################
        skin_widget = skinning_widget.SkinningWidget(model=self.model)
        tab.addTab(skin_widget, 'Skin')
        ########################################################################

        layout.addWidget(tab)
        layout.addStretch(100)

        self.setLayout(layout)
        ########################################################################

        self._initialize()
        LOGGER.info('Rigging Panel Succesfully Loaded.')

    def _initialize(self):
        logger = logging.getLogger('_initialize')
        logger.setLevel(logging.INFO)
        logger.debug(
            'self.model.transform_type_index: {}'.format(
                self.model.transform_type_index))
        self.transform_type_combo_box.setCurrentIndex(
            self.model.transform_type_index)
        self.shape_type_combo_box.setCurrentIndex(
            self.model.shape_type_index)
        self.shape_preset_combo_box.setCurrentIndex(
            self.model.shape_preset_index)
        self.shape_direction_combo_box.setCurrentIndex(
            self.model.shape_direction_index)
        self._update_hideable_widgets()

    def _update_hideable_widgets(self):
        for widget in self.hideable_widgets:
            widget.setEnabled(self.shape_type_combo_box.get() == 'nurbsCurve')

    def transform_type_activated(self, index):
        logger = logging.getLogger('transform_type_activated')
        logger.setLevel(logging.DEBUG)
        self.model.transform_type_index = index
        logger.debug(
            'self.model.transform_type_index: {}'.format(
                self.model.transform_type_index))
        self.model.transform_type = self.transform_type_combo_box.get()

    def shape_type_activated(self, index):
        self.model.shape_type_index = index
        self.model.shape_type = self.shape_type_combo_box.get()
        self._update_hideable_widgets()

    def shape_preset_activated(self, index):
        self.model.shape_preset_index = index
        self.model.shape_preset = self.shape_preset_combo_box.get()
        print(self.model.__dict__)

    def shape_direction_activated(self, index):
        self.model.shape_direction_index = index
        self.model.shape_direction = self.shape_direction_combo_box.get()
        print(self.model.__dict__)

    def feature_activated(self, index):
        logger = logging.getLogger('feature_activated')
        logger.setLevel(logging.INFO)

        self.model.features_combo_box_index = index
        logger.debug('self.model.features_combo_box_index: {}'.format(
            self.model.features_combo_box_index))
        for i, widget in enumerate(self.feature_widgets):
            if i == index:
                logger.debug('Adding widget: {}'.format(widget))
                widget.setVisible(True)
            else:
                logger.debug('Removing widget: {}'.format(widget))
                widget.setVisible(False)
        logger.debug('Resizing to 10, 10...')
        self.resize(10, 10)

    def create(self):
        '''
            Create items
        '''
        transform_type = self.transform_type_combo_box.get()
        shape_type = self.shape_type_combo_box.get()
        shape_preset = self.shape_preset_combo_box.get()
        shape_direction = self.shape_direction_combo_box.get()

        logger = logging.getLogger('create_items')
        logger.setLevel(logging.DEBUG)

        logger.debug('-' * 80)
        logger.debug('transform_type: {}'.format(transform_type))
        logger.debug('shape_type: {}'.format(shape_type))
        logger.debug('shape_preset: {}'.format(shape_preset))
        logger.debug('shape_direction: {}'.format(shape_direction))
        logger.debug('-' * 80)

        self.controller.create_items(
            transform_type=transform_type,
            shape_type=shape_type,
            shape_preset=shape_preset,
            shape_direction=shape_direction)
