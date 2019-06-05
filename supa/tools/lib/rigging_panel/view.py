import logging
from qtpy import QtWidgets, QtGui, QtCore
from supa.tools.lib.ui.templates import dockable_ui
from supa.tools.lib.ui.tools import ui_tools
from supa.tools.lib.ui.bank import type_combo_box, axis_combo_box
from supa.tools.lib.ui.blocs import create_from_loops_ui, rivets_ui

reload(dockable_ui)
reload(ui_tools)
reload(type_combo_box)
reload(axis_combo_box)
reload(create_from_loops_ui)
reload(rivets_ui)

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
        icon_path = ui_tools.get_generic_icon(icon_name)
        logger.debug('{}icon_path: {}'.format(SPACE, icon_path))
        if not icon_path:
            return None
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)
        logger.debug('{}returning: {}'.format(SPACE * 2, icon))
        return icon

    def __init__(self, controller, model, parent=None):
        super(View, self).__init__(parent=parent)

        self.model = model
        self.controller = controller



        extra_models = (
            create_from_loops_ui.GenerateFromLoopsModel(),
            rivets_ui.RivetsUiModel(),
        )
        for extra_model in extra_models:
            self.model.extend_model(extra_model)

        # gears_icon_path = ui_tools.get_generic_icon('gears')
        # pixmap = QtGui.QPixmap(gears_icon_path)
        # icon = QtGui.QIcon(pixmap)

        self.setWindowIcon(self.get_new_icon('gears'))

        layout = QtWidgets.QVBoxLayout()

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
            combo_box.setToolTip(ui_tools.get_tool_tip(callback))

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

        # Buttons
        buttons_layout = QtWidgets.QGridLayout()
        settings = (
            (self._create_items, 10),
            (self.controller.set_color, 0),
            (self.controller.resize, 0),
        )
        for column, (callback, stretch_value) in enumerate(settings):
            name = ui_tools.get_name_from_callback(callback)
            icon = self.get_new_icon(callback.__name__)
            if not icon:
                button = QtWidgets.QPushButton(name)
            else:
                button = QtWidgets.QPushButton(icon, '')
            button.setToolTip(ui_tools.get_tool_tip(callback))
            button.clicked.connect(callback)
            buttons_layout.addWidget(button, 0, column)
            buttons_layout.setColumnStretch(column, stretch_value)

        # Features
        features_group_box = QtWidgets.QGroupBox('Features')
        features_group_box.setCheckable(True)
        features_group_box.toggled.connect(self._features_group_box_toggled)
        features_group_box.setChecked(self.model.features_state)

        features_layout = QtWidgets.QVBoxLayout()

        self.features_visibility_widget = QtWidgets.QWidget()

        features_visibility_layout = QtWidgets.QVBoxLayout()

        self.features_combo_box = QtWidgets.QComboBox()
        features_visibility_layout.addWidget(self.features_combo_box)

        self.feature_widgets = []
        self.features = {
            'Create from Loops': create_from_loops_ui.CreateFromLoopsUi,
            'Rivet': rivets_ui.RivetsUi,
        }
        for label, _class in self.features.iteritems():
            self.features_combo_box.addItem(label)
            widget = _class(self.model)
            features_visibility_layout.addWidget(widget)
            self.feature_widgets.append(widget)

        self.features_combo_box.setCurrentIndex(
            self.model.features_combo_box_index)
        self.features_combo_box.activated.connect(self.feature_activated)

        self.features_visibility_widget.setLayout(features_visibility_layout)

        features_layout.addWidget(self.features_visibility_widget)

        features_group_box.setLayout(features_layout)

        layout.addLayout(combo_boxes_layout)
        layout.addLayout(buttons_layout)
        layout.addWidget(features_group_box)

        layout.addStretch(100)

        self.setLayout(layout)

        self._initialize()
        LOGGER.info('Rigging Panel Succesfully Loaded.')

    def _features_group_box_toggled(self, state):
        self.features_state = state
        self._update_features_visibility()

    def _update_features_visibility(self):
        self.features_visibility_widget.setVisible(self.features_state)
        self.resize(10, 10)

    def _update_hideable_widgets(self):
        for widget in self.hideable_widgets:
            widget.setEnabled(self.shape_type_combo_box.get() == 'nurbsCurve')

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
        self.feature_activated(self.features_combo_box.currentIndex())
        self._update_features_visibility()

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

    def _create_items(self):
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
