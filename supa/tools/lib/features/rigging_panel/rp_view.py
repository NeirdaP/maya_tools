"""Rigging Panel View."""
import logging
from qtpy import QtWidgets, QtGui, QtCore
from supa.tools.lib.ressources import ressources_manager
from smks_core.utils.maya import selection
from supa.tools.lib.py_tools.qt import combo_boxes as cb, decorators, dialogs
from supa.tools.lib.py_tools.qt import dockable_ui, smart_widgets as sw, utils
from supa.tools.lib.py_tools.ui import shape_tools_widget
from supa.tools.lib.py_tools.ui.blocs import create_from_loops_ui, rig_fk_ui
from supa.tools.lib.py_tools.ui.blocs import rig_wheel_ui, constraint_switch_ui
from supa.tools.lib.py_tools.ui.blocs import update_shape_ui, rig_selected_ui
from supa.tools.lib.py_tools.ui.blocs import curve_tools_ui, attribute_tools_ui
from supa.tools.lib.py_tools.ui.blocs import bend_tools, xforms_ui
from supa.tools.lib.py_tools.ui.blocs import visibility_switch_ui
from supa.tools.lib.py_tools.ui.blocs import generate_from_ffd_ui
# from supa.tools.lib.py_tools.ui.blocs import skin_tools, skin_export
from supa.tools.lib.py_tools.ui.blocs import curve_script_ui
from supa.tools.lib.features.rig_eye import view as rig_eye_ui
from supa.tools.lib.features.smart_arcs import sa_model, sa_view

SPACE = ' ' * 4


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
            create_from_loops_ui.GenerateFromLoopsModel,
            rig_wheel_ui.RigWheelModel,
            constraint_switch_ui.ConstraintSwitchModel,
            rig_fk_ui.RigFkChainModel,
            # skin_tools.SkinToolsModel,
            update_shape_ui.UpdateShapeUiModel,
            rig_selected_ui.RigSelectedUiModel,
            bend_tools.BendToolsModel,
            attribute_tools_ui.AttributeToolsUiModel,
            xforms_ui.XformsUiModel,
            visibility_switch_ui.VisibilitySwitchModel,
            generate_from_ffd_ui.GenerateItemsFromFfdUiModel,
            rig_eye_ui.RigEyeUiModel,
            sa_model.SmartArcsModel,
            curve_script_ui.CurveScriptModel,
        )
        for extra_model in extra_models:
            self.model.extend_model(extra_model())
        # ----------------------------------------------------------------------

        # Qt ##################################################################

        self.setWindowIcon(self.get_new_icon('gears'))

        layout = QtWidgets.QVBoxLayout()

        create_layout = QtWidgets.QVBoxLayout()

        # Menu bar

        menus_layout = QtWidgets.QGridLayout()
        for column, menu_name in enumerate([
            'Transform Type',
            'Shape Type',
            'Shape Preset',
            'Shape Direction',
            'Rig Mode',
            'Naming Convention'
        ]):
            sub_layout = QtWidgets.QVBoxLayout()
            menu_bar = QtWidgets.QMenuBar()
            menu_bar.addMenu(menu_name)
            sub_layout.addWidget(menu_bar)
            menus_layout.addLayout(sub_layout, 0, column)
        layout.addLayout(menus_layout)

        # Combo Boxes ---------------------------------------------------------
        combo_boxes_layout = QtWidgets.QHBoxLayout()
        self.hideable_widgets = []
        hideable_class = (cb.ShapePresetComboBox, cb.ShapeDirectionComboBox)
        settings = (
            (cb.TransformTypeComboBox, self._transform_type_activated),
            (cb.ShapeTypeComboBox, self.shape_type_activated),
            (cb.ShapePresetComboBox, self._shape_preset_activated),
            (cb.ShapeDirectionComboBox, self._shape_direction_activated),
            (cb.RigModeComboBox, self._rig_mode_activated),
            (cb.NamingConventionComboBox, self._naming_convention_activated),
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
        self.naming_convention_combo_box = combo_box_widgets[5]

        combo_boxes_layout.addStretch()
        # ----------------------------------------------------------------------

        # Buttons -------------------------------------------------------------
        buttons_layout = QtWidgets.QGridLayout()
        settings = (
            (self._create, 10, True),
            (self._create_multiple, 10, True),
            (self._set_color, 0, False),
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
            # (rig_eye_ui.RigEyeUi, 'eye'),
            (rig_wheel_ui.RigWheelUi, 'wheel'),
            (rig_fk_ui.RigFkChainUi, 'fk_chain'),
            (bend_tools.BendTools, 'bend'),
            (constraint_switch_ui.ConstraintSwitchUi, 'constraint_switch'),
            (visibility_switch_ui.VisibilitySwitchUi, 'visibility_switch'),
            # (skin_tools.SkinTools, 'copy'),
            # (skin_export.SkinExport, 'export'),
            (sa_view.SmartArcsView, 'smart_arc'),
            (shape_tools_widget.ShapeToolsWidget, 'shape_tools'),
        )
        smart_arc_view_widget = None
        for i, (feature, icon_name) in enumerate(feature_settings):
            container = QtWidgets.QWidget()
            container_layout = QtWidgets.QHBoxLayout()
            container.setLayout(container_layout)
            # logging.info('feature: {}'.format(feature.__name__))
            widget = feature(self.controller)
            label = utils.get_tool_tip(feature)
            logging.debug('{}icon_name: {}'.format(SPACE * 2, icon_name))
            icon = sw.SmartIcon(icon_name)
            logging.debug('{}widget: {}'.format(SPACE * 3, widget))
            logging.debug('{}icon: {}'.format(SPACE * 3, icon))
            logging.debug('{}icon_name: {}'.format(SPACE * 3, icon_name))
            container_layout.addWidget(widget)
            container_layout.addStretch()
            create_tab.addTab(container, icon, '')
            create_tab.setTabToolTip(i, utils.get_tool_tip(widget))
            if type(widget) is sa_view.SmartArcsView:
                smart_arc_view_widget = widget

        # smart_arcs_ctrl = sa_controller.SmartArcsController(
        #     model=self.model, view=smart_arc_view_widget)

        # create_tab.addTab(widget, label)
        # ----------------------------------------------------------------------

        create_layout.addLayout(combo_boxes_layout)
        create_layout.addLayout(buttons_layout)
        create_layout.addWidget(create_tab)
        create_layout.addStretch(100)

        # create_widget.setLayout(create_layout)

        # tab.addTab(create_widget, 'Create')
        #######################################################################

        # Skin Tab ############################################################
        # skin_widget = skin_tools.SkinTools(model=self.model)
        #######################################################################

        layout.addLayout(create_layout)
        layout.addStretch(100)

        self.setLayout(layout)
        #######################################################################

        self._initialize()
        logging.debug('Rigging Panel Succesfully Loaded.')

    def _initialize(self):
        settings = (
            (self.transform_type_combo_box, self.model.transform_type_index),
            (self.shape_type_combo_box, self.model.shape_type_index),
            (self.shape_preset_combo_box, self.model.shape_preset_index),
            (self.shape_direction_combo_box, self.model.shape_direction_index),
        )
        for combo_box, index in settings:
            combo_box.initialize(index)
        self._update_hideable_widgets()

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def transform_type(self):
        return self.transform_type_combo_box.get()

    @property
    def shape_type(self):
        return self.shape_type_combo_box.get()

    @property
    def shape_preset(self):
        return self.shape_preset_combo_box.get()

    @property
    def shape_direction(self):
        return self.shape_direction_combo_box.get()

    @property
    def naming_convention(self):
        return self.naming_convention_combo_box.get()

    @property
    def rig_mode(self):
        return self.rig_mode_combo_box.get()

    @property
    def auto_color(self):
        return True

    @property
    def base_name(self):
        name_dialog = dialogs.NameInputDialog(
            self.get_pre_filled_base_name(), parent=self)
        if name_dialog.exec_():
            return name_dialog.textValue()
        raise RuntimeError('Aborted by user.')

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    #  __                  __        __        __
    # /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
    # \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/
    def _update_hideable_widgets(self):
        for widget in self.hideable_widgets:
            widget.setEnabled(self.shape_type == 'nurbsCurve')

    def _transform_type_activated(self, index):
        self.model.transform_type_index = index
        self.model.transform_type = self.transform_type

    def shape_type_activated(self, index):
        self.model.shape_type_index = index
        self.model.shape_type = self.shape_type
        self._update_hideable_widgets()

    def _shape_preset_activated(self, index):
        self.model.shape_preset_index = index
        self.model.shape_preset = self.shape_preset
        logging.debug('self.model.shape_preset_index: {}'.format(
            self.model.shape_preset_index))

    def _shape_direction_activated(self, index):
        self.model.shape_direction_index = index
        self.model.shape_direction = self.shape_direction

    def _rig_mode_activated(self, index):
        self.model.rig_mode_index = index
        self.model.rig_mode = self.rig_mode

    def _naming_convention_activated(self, index):
        self.model.naming_convention_index = index
        self.model.naming_convention = self.naming_convention

    @decorators.notify_user
    def _set_color(self):
        self.controller.set_color()

    @decorators.notify_user
    def _create(self):
        """Create items."""
        self.controller.create_items(
            transform_type=self.transform_type,
            shape_type=self.shape_type,
            shape_preset=self.shape_preset,
            shape_direction=self.shape_direction)

    @decorators.notify_user
    def _create_multiple(self):
        """Create items."""
        self.controller.create_multiple_items(
            transform_type=self.transform_type,
            shape_type=self.shape_type,
            shape_preset=self.shape_preset,
            shape_direction=self.shape_direction)
