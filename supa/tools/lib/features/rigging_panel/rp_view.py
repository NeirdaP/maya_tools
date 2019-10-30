"""Rigging Panel View."""
import logging
import maya.utils
from qtpy import QtWidgets, QtGui, QtCore
from supa.tools.lib.py_tools.qt import dockable_ui, smart_widgets as sw
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt import utils
from supa.tools.lib.py_tools.qt import combo_boxes
from supa.tools.lib.py_tools.ui.blocs import create_from_loops_ui
from supa.tools.lib.py_tools.ui.blocs import rig_wheel_ui, constraint_switch_ui
from supa.tools.lib.py_tools.ui.blocs import update_shape_ui, rig_selected_ui
from supa.tools.lib.py_tools.ui.blocs import curve_tools_ui, attribute_tools_ui
from supa.tools.lib.py_tools.ui.blocs import display_ui, xforms_ui
from supa.tools.lib.py_tools.ui.blocs import visibility_switch_ui
from supa.tools.lib.py_tools.ui.blocs import generate_from_ffd_ui
from supa.tools.lib.py_tools.ui.blocs import skin_tools, skin_export
from supa.tools.lib.py_tools.ui.blocs import shapes_export
from supa.tools.lib.features.rig_eye import view as rig_eye_ui
from supa.tools.lib.features.smart_arcs import sa_model, sa_view, sa_controller

# reload(dockable_ui)
# reload(sw)
# reload(ressources_manager)
# reload(utils)
# reload(combo_boxes)
# reload(create_from_loops_ui)
# reload(rig_wheel_ui)
# reload(rig_eye_ui)
# reload(constraint_switch_ui)
# reload(update_shape_ui)
# reload(rig_selected_ui)
# reload(curve_tools_ui)
# reload(attribute_tools_ui)
# reload(display_ui)
# reload(xforms_ui)
# reload(visibility_switch_ui)
# reload(generate_from_ffd_ui)
# reload(skin_tools)
# reload(skin_export)
# reload(sa_model)
# reload(sa_view)
# reload(shapes_export)
# reload(sa_controller)

SPACE = ' ' * 4

print 'je me fais reload venere'

class View(dockable_ui.DockableUi):
    """Build Rigging Panel."""

    ui_name = 'Rigging_Panel'

    @staticmethod
    def get_new_icon(icon_name):
        """Get new icon."""
        logging.debug('looking for icon {}...'.format(icon_name))
        icon_path = ressources_manager.get_icon_path(icon_name)
        logging.debug('{}icon_path: {}'.format(SPACE, icon_path))
        if not icon_path:
            return None
        pixmap = QtGui.QPixmap(icon_path)
        icon = QtGui.QIcon(pixmap)
        logging.debug('{}returning: {}'.format(SPACE * 2, icon))
        return icon

    def __init__(self, controller, model, parent=None):
        """Constructor."""
        super(View, self).__init__(parent=parent)

        self.controller = controller

        # Update Model --------------------------------------------------------
        self.model = model

        extra_models = (
            create_from_loops_ui.GenerateFromLoopsModel(),
            rig_wheel_ui.RigWheelModel(),
            constraint_switch_ui.ConstraintSwitchModel(),
            skin_tools.SkinToolsModel(),
            update_shape_ui.UpdateShapeUiModel(),
            rig_selected_ui.RigSelectedUiModel(),
            attribute_tools_ui.AttributeToolsUiModel(),
            xforms_ui.XformsUiModel(),
            visibility_switch_ui.VisibilitySwitchModel(),
            generate_from_ffd_ui.GenerateItemsFromFfdUiModel(),
            rig_eye_ui.RigEyeUiModel(),
            sa_model.SmartArcsModel(),
        )
        for extra_model in extra_models:
            self.model.extend_model(extra_model)
        # ----------------------------------------------------------------------

        # Qt ##################################################################

        self.setWindowIcon(self.get_new_icon('gears'))

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(QtWidgets.QLabel('Je suis ta mere'))

        # tab = QtWidgets.QTabWidget()

        # create_widget = QtWidgets.QWidget()

        create_layout = QtWidgets.QVBoxLayout()

        # Combo Boxes ---------------------------------------------------------
        combo_boxes_layout = QtWidgets.QHBoxLayout()
        self.hideable_widgets = []
        hideable_class = (
            combo_boxes.ShapePresetComboBox,
            combo_boxes.ShapeDirectionComboBox,)
        settings = (
            (
                combo_boxes.TransformTypeComboBox,
                self.transform_type_activated
            ),
            (
                combo_boxes.ShapeTypeComboBox,
                self.shape_type_activated
            ),
            (
                combo_boxes.ShapePresetComboBox,
                self.shape_preset_activated
            ),
            (
                combo_boxes.ShapeDirectionComboBox,
                self.shape_direction_activated
            ),
            (
                combo_boxes.RigModeComboBox,
                self.rig_mode_activated
            ),
        )
        combo_box_widgets = []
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

            combo_box_widgets.append(combo_box)
        self.transform_type_combo_box = combo_box_widgets[0]
        self.shape_type_combo_box = combo_box_widgets[1]
        self.shape_preset_combo_box = combo_box_widgets[2]
        self.shape_direction_combo_box = combo_box_widgets[3]
        self.rig_mode_combo_box = combo_box_widgets[4]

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
            (rig_selected_ui.RigSelectedUi, 'rig'),
            (create_from_loops_ui.CreateFromLoopsUi, 'loops'),
            (update_shape_ui.UpdateShapeUi, 'shapes'),
            (curve_tools_ui.CurveToolsUi, 'curve'),
            (attribute_tools_ui.AttributeToolsUi, 'attributes'),
            (xforms_ui.XformsUi, 'local_axes_on'),
            (generate_from_ffd_ui.GenerateItemsFromFfdUi, 'ffd'),
            (rig_eye_ui.RigEyeUi, 'eye'),
            (rig_wheel_ui.RigWheelUi, 'wheel'),
            (constraint_switch_ui.ConstraintSwitchUi, 'constraint_switch'),
            (visibility_switch_ui.VisibilitySwitchUi, 'visibility_switch'),
            (skin_tools.SkinTools, 'copy'),
            (skin_export.SkinExport, 'export'),
            (sa_view.SmartArcsView, 'smart_arc'),
            (shapes_export.ShapesExport, 'shape_export'),
        )
        smart_arc_view_widget = None
        for i, (feature, icon_name) in enumerate(feature_settings):
            widget = feature(model=self.model)
            label = utils.get_tool_tip(feature)
            logging.debug('{}icon_name: {}'.format(SPACE * 2, icon_name))
            icon = sw.SmartIcon(icon_name)
            logging.debug('{}widget: {}'.format(SPACE * 3, widget))
            logging.debug('{}icon: {}'.format(SPACE * 3, icon))
            logging.debug('{}icon_name: {}'.format(SPACE * 3, icon_name))
            create_tab.addTab(widget, icon, '')
            create_tab.setTabToolTip(i, utils.get_tool_tip(widget))
            if type(widget) is sa_view.SmartArcsView:
                smart_arc_view_widget = widget

        smart_arcs_ctrl = sa_controller.SmartArcsController(
            model=self.model, view=smart_arc_view_widget)

            # create_tab.addTab(widget, label)
        # ----------------------------------------------------------------------

        create_layout.addLayout(combo_boxes_layout)
        create_layout.addLayout(buttons_layout)
        create_layout.addWidget(create_tab)
        create_layout.addStretch(100)

        # create_widget.setLayout(create_layout)

        # tab.addTab(create_widget, 'Create')
        ########################################################################

        # Skin Tab #############################################################
        skin_widget = skin_tools.SkinTools(model=self.model)
        # tab.addTab(skin_widget, 'Skin')
        ########################################################################

        layout.addLayout(create_layout)
        layout.addStretch(100)

        self.setLayout(layout)
        ########################################################################

        self._initialize()
        logging.info('Rigging Panel Succesfully Loaded.')

    def _initialize(self):
        logging.debug('model stored combo_box indexes:')
        logging.debug('{}self.model.transform_type_index: {}'.format(
            SPACE, self.model.transform_type_index))
        logging.debug('{}self.model.shape_type_index: {}'.format(
            SPACE, self.model.shape_type_index))
        logging.debug('{}self.model.shape_preset_index: {}'.format(
            SPACE, self.model.shape_preset_index))
        logging.debug('{}self.model.shape_direction_index: {}'.format(
            SPACE, self.model.shape_direction_index))

        self.model.transform_type = self.transform_type_combo_box.initialize(
            self.model.transform_type_index)
        self.model.shape_type = self.shape_type_combo_box.initialize(
            self.model.shape_type_index)
        self.model.shape_preset = self.shape_preset_combo_box.initialize(
            self.model.shape_preset_index)
        self.model.shape_direction = self.shape_direction_combo_box.initialize(
            self.model.shape_direction_index)
        self._update_hideable_widgets()

        logging.debug('Current config:')
        logging.debug('{}self.model.transform_type: {}'.format(
            SPACE, self.model.transform_type))
        logging.debug('{}self.model.shape_type: {}'.format(
            SPACE, self.model.shape_type))
        logging.debug('{}self.model.shape_preset: {}'.format(
            SPACE, self.model.shape_preset))
        logging.debug('{}self.model.shape_direction: {}'.format(
            SPACE, self.model.shape_direction))

    def _update_hideable_widgets(self):
        for widget in self.hideable_widgets:
            widget.setEnabled(self.shape_type_combo_box.get() == 'nurbsCurve')

    def transform_type_activated(self, index):
        self.model.transform_type_index = index
        logging.debug(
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

    def rig_mode_activated(self, index):
        self.model.rig_mode_index = index
        self.model.rig_mode = self.rig_mode_combo_box.get()
        print(self.model.__dict__)

    def create(self):
        """Create items."""
        transform_type = self.transform_type_combo_box.get()
        shape_type = self.shape_type_combo_box.get()
        shape_preset = self.shape_preset_combo_box.get()
        shape_direction = self.shape_direction_combo_box.get()

        logging.debug('-' * 80)
        logging.debug('transform_type: {}'.format(transform_type))
        logging.debug('shape_type: {}'.format(shape_type))
        logging.debug('shape_preset: {}'.format(shape_preset))
        logging.debug('shape_direction: {}'.format(shape_direction))
        logging.debug('-' * 80)

        self.controller.create_items(
            transform_type=transform_type,
            shape_type=shape_type,
            shape_preset=shape_preset,
            shape_direction=shape_direction)
