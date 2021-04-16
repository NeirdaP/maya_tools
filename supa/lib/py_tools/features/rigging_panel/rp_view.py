"""Rigging Panel View."""
import logging
from qtpy import QtWidgets
from smks_core.utils.maya import selection
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import utils
# from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt.input_dialogs.bank import NameInputDialog
from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt.dialogs import shape_tools_dialog
from supa.lib.py_tools.qt.widgets import create_from_loops_ui
from supa.lib.py_tools.qt.widgets import rig_fk_ui
from supa.lib.py_tools.qt.widgets import rig_wheel_ui
from supa.lib.py_tools.qt.widgets import constraint_switch_ui
from supa.lib.py_tools.qt.widgets import update_shape_ui
from supa.lib.py_tools.qt.widgets import rig_selected_ui
from supa.lib.py_tools.qt.widgets import curve_tools_ui
# from supa.lib.py_tools.qt.widgets import attribute_tools_ui
from supa.lib.py_tools.qt.widgets import bend_tools, xforms_ui
from supa.lib.py_tools.qt.widgets import visibility_switch_ui
from supa.lib.py_tools.qt.widgets import generate_from_ffd_ui
from supa.lib.py_tools.qt.widgets import curve_script_ui
from supa.lib.py_tools.qt.layouts import combo_menu_layouts as cml
# from supa.lib.py_tools.features.rig_eye import eye_view
from supa.lib.py_tools.features.smart_arcs import sa_model
from supa.lib.py_tools.features.smart_arcs import sa_view

SPACE = ' ' * 4


class MenusLayout(QtWidgets.QHBoxLayout):
    def __init__(self, *args, **kwargs):
        super(MenusLayout, self).__init__(*args, **kwargs)
        self.setContentsMargins(0, 0, 0, 0)
        self.transform_type_layout = cml.TransformTypeComboMenuLayout()
        self.shape_type_layout = cml.ShapeTypeComboMenuLayout()
        self.shape_preset_layout = cml.ShapePresetComboMenuLayout()
        self.shape_direction_layout = cml.ShapeDirectionComboMenuLayout()
        self.rig_mode_layout = cml.RigModeComboMenuLayout()
        self.naming_convention_layout = cml.NamingConventionComboMenuLayout()

        self.addLayout(self.transform_type_layout)
        self.addLayout(self.shape_type_layout)
        self.addLayout(self.shape_preset_layout)
        self.addLayout(self.shape_direction_layout)
        self.addLayout(self.rig_mode_layout)
        self.addLayout(self.naming_convention_layout)
        self.addStretch()

    @property
    def transform_type(self):
        logging.info('transform_type: {}'.format(
            self.transform_type_layout.get()))
        return self.transform_type_layout.get()

    @property
    def shape_type(self):
        logging.info('shape_type: {}'.format(self.shape_type_layout.get()))
        return self.shape_type_layout.get()

    @property
    def shape_preset(self):
        logging.info('shape_preset: {}'.format(self.shape_preset_layout.get()))
        return self.shape_preset_layout.get()

    @property
    def shape_direction(self):
        logging.info('shape_direction: {}'.format(
            self.shape_direction_layout.get()))
        return self.shape_direction_layout.get()

    @property
    def naming_convention(self):
        logging.info('naming_convention: {}'.format(
            self.naming_convention_layout.get()))
        return self.naming_convention_layout.get()

    @property
    def rig_mode(self):
        logging.info('rig_mode: {}'.format(self.rig_mode_layout.get()))
        return self.rig_mode_layout.get()


# class ComboBoxesLayout(QtWidgets.QHBoxLayout):
#     def __init__(self, model, *args, **kwargs):
#         super(ComboBoxesLayout, self).__init__(*args, **kwargs)
#         self.model = model

#         self.hideable_widgets = []
#         hideable_class = (cb.ShapePresetComboBox, cb.ShapeDirectionComboBox)
#         settings = (
#             (cb.TransformTypeComboBox, self._transform_type_activated),
#             (cb.ShapeTypeComboBox, self.shape_type_activated),
#             (cb.ShapePresetComboBox, self._shape_preset_activated),
#             (cb.ShapeDirectionComboBox, self._shape_direction_activated),
#             (cb.RigModeComboBox, self._rig_mode_activated),
#             (cb.NamingConventionComboBox, self._naming_convention_activated),
#         )
#         combo_box_widgets = []
#         for combo_box_class, callback in settings:
#             v_layout = QtWidgets.QVBoxLayout()

#             label = QtWidgets.QLabel(combo_box_class.__doc__.strip())
#             label.setAlignment(QtCore.Qt.AlignCenter)

#             combo_box = combo_box_class()
#             combo_box.activated.connect(callback)
#             combo_box.setToolTip(utils.get_tool_tip(callback))

#             if combo_box_class in hideable_class:
#                 self.hideable_widgets.append(label)
#                 self.hideable_widgets.append(combo_box)

#             v_layout.addWidget(label)
#             v_layout.addWidget(combo_box)
#             v_layout.addStretch()

#             self.addLayout(v_layout)

#             combo_box_widgets.append(combo_box)
#         self.transform_type_combo_box = combo_box_widgets[0]
#         self.shape_type_combo_box = combo_box_widgets[1]
#         self.shape_preset_combo_box = combo_box_widgets[2]
#         self.shape_direction_combo_box = combo_box_widgets[3]
#         self.rig_mode_combo_box = combo_box_widgets[4]
#         self.naming_convention_combo_box = combo_box_widgets[5]

#         self.addStretch()

#         self._initialize()

#     @property
#     def transform_type(self):
#         return self.transform_type_combo_box.get()

#     @property
#     def shape_type(self):
#         return self.shape_type_combo_box.get()

#     @property
#     def shape_preset(self):
#         return self.shape_preset_combo_box.get()

#     @property
#     def shape_direction(self):
#         return self.shape_direction_combo_box.get()

#     @property
#     def naming_convention(self):
#         return self.naming_convention_combo_box.get()

#     @property
#     def rig_mode(self):
#         return self.rig_mode_combo_box.get()

#     def _initialize(self):
#         settings = (
#             (self.transform_type_combo_box, self.model.transform_type_index),
#             (self.shape_type_combo_box, self.model.shape_type_index),
#             (self.shape_preset_combo_box, self.model.shape_preset_index),
#             (self.shape_direction_combo_box, self.model.shape_direction_index),
#         )
#         for combo_box, index in settings:
#             combo_box.initialize(index)
#         self._update_hideable_widgets()

#     def _transform_type_activated(self, index):
#         self.model.transform_type_index = index
#         self.model.transform_type = self.transform_type

#     def shape_type_activated(self, index):
#         self.model.shape_type_index = index
#         self.model.shape_type = self.shape_type
#         self._update_hideable_widgets()

#     def _shape_preset_activated(self, index):
#         self.model.shape_preset_index = index
#         self.model.shape_preset = self.shape_preset
#         logging.debug('self.model.shape_preset_index: {}'.format(
#             self.model.shape_preset_index))

#     def _shape_direction_activated(self, index):
#         self.model.shape_direction_index = index
#         self.model.shape_direction = self.shape_direction

#     def _rig_mode_activated(self, index):
#         self.model.rig_mode_index = index
#         self.model.rig_mode = self.rig_mode

#     def _naming_convention_activated(self, index):
#         self.model.naming_convention_index = index
#         self.model.naming_convention = self.naming_convention

#     def _update_hideable_widgets(self):
#         for widget in self.hideable_widgets:
#             widget.setEnabled(self.shape_type == 'nurbsCurve')


class ButtonsLayout(QtWidgets.QGridLayout):
    def __init__(self, controller, *args, **kwargs):
        super(ButtonsLayout, self).__init__(*args, **kwargs)
        self.controller = controller
        settings = (
            (self._create, 5, True),
            (self._create_multiple, 5, True),
            (self._set_color, 0, False),
            (self.controller.resize, 0, False),
        )
        for column, (callback, stretch_value, label) in enumerate(settings):
            button = sw.SmartButton(callback, smart_icon=True, label=label)
            self.addWidget(button, 0, column)
            self.setColumnStretch(column, stretch_value)

    @decorators.notify_user
    def _set_color(self):
        self.controller.set_color()

    @decorators.notify_user
    def _create(self):
        """Create items."""
        self.controller.create_items(
            transform_type=self.controller.transform_type,
            shape_type=self.controller.shape_type,
            shape_preset=self.controller.shape_preset,
            shape_direction=self.controller.shape_direction)

    @decorators.notify_user
    def _create_multiple(self):
        """Create items."""
        self.controller.create_multiple_items(
            transform_type=self.controller.transform_type,
            shape_type=self.controller.shape_type,
            shape_preset=self.controller.shape_preset,
            shape_direction=self.controller.shape_direction)


class TabsWidget(QtWidgets.QTabWidget):
    def __init__(self, controller, *args, **kwargs):
        super(TabsWidget, self).__init__(*args, **kwargs)
        feature_settings = (
            (rig_selected_ui.RigSelectedUi, 'rig'),
            (create_from_loops_ui.CreateFromLoopsUi, 'loops'),
            (update_shape_ui.UpdateShapeUi, 'shapes'),
            (curve_tools_ui.CurveToolsUi, 'curve'),
            # (attribute_tools_ui.AttributeToolsUi, 'attributes'),
            (xforms_ui.XformsUi, 'local_axes_on'),
            (generate_from_ffd_ui.GenerateItemsFromFfdUi, 'ffd'),
            (rig_wheel_ui.RigWheelUi, 'wheel'),
            (rig_fk_ui.RigFkChainUi, 'fk_chain'),
            (bend_tools.BendTools, 'bend'),
            (constraint_switch_ui.ConstraintSwitchUi, 'constraint_switch'),
            (visibility_switch_ui.VisibilitySwitchUi, 'visibility_switch'),
            (sa_view.SmartArcsView, 'smart_arc'),
            (shape_tools_dialog.ShapeToolsDialog, 'shape_tools'),
        )
        smart_arc_view_widget = None
        for i, (feature, icon_name) in enumerate(feature_settings):
            container = QtWidgets.QWidget()
            container_layout = QtWidgets.QHBoxLayout()
            container.setLayout(container_layout)
            # logging.info('feature: {}'.format(feature.__name__))
            widget = feature(controller)
            # label = utils.get_tool_tip(feature)
            logging.debug('{}icon_name: {}'.format(SPACE * 2, icon_name))
            icon = sw.SmartIcon(icon_name)
            logging.debug('{}widget: {}'.format(SPACE * 3, widget))
            logging.debug('{}icon: {}'.format(SPACE * 3, icon))
            logging.debug('{}icon_name: {}'.format(SPACE * 3, icon_name))
            container_layout.addWidget(widget)
            container_layout.addStretch()
            self.addTab(container, icon, '')
            self.setTabToolTip(i, utils.get_tool_tip(widget))
            if type(widget) is sa_view.SmartArcsView:
                smart_arc_view_widget = widget


class View(MayaDockableDialog):
    """Build Rigging Panel."""

    ui_name = 'Rigging_Panel'

    def __init__(self, controller, model, parent=None):
        """Constructor."""
        super(View, self).__init__(parent=parent)

        self.controller = controller
        self.model = model

        self._update_model()

        self.setWindowIcon(sw.SmartIcon('gears'))
        self.setLayout(QtWidgets.QVBoxLayout())
        # self.layout().addWidget(QtWidgets.QLabel('LOLILOL'))
        self._fill_layout()

        logging.debug('Rigging Panel Succesfully Loaded.')

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def transform_type(self):
        return self.combo_menu_layout.transform_type
        # return self.combo_boxes_layout.transform_type

    @property
    def shape_type(self):
        return self.combo_menu_layout.shape_type
        # return self.combo_boxes_layout.shape_type

    @property
    def shape_preset(self):
        return self.combo_menu_layout.shape_preset
        # return self.combo_boxes_layout.shape_preset

    @property
    def shape_direction(self):
        return self.combo_menu_layout.shape_direction
        # return self.combo_boxes_layout.shape_direction

    @property
    def naming_convention(self):
        return self.combo_menu_layout.naming_convention
        # return self.combo_boxes_layout.naming_convention

    @property
    def rig_mode(self):
        return self.combo_menu_layout.rig_mode
        # return self.combo_boxes_layout.rig_mode

    @property
    def auto_color(self):
        return True

    @property
    def base_name(self):
        name_dialog = NameInputDialog(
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
    def _update_model(self):
        extra_models = (
            create_from_loops_ui.GenerateFromLoopsModel,
            rig_wheel_ui.RigWheelModel,
            constraint_switch_ui.ConstraintSwitchModel,
            rig_fk_ui.RigFkChainModel,
            update_shape_ui.UpdateShapeUiModel,
            rig_selected_ui.RigSelectedUiModel,
            bend_tools.BendToolsModel,
            # attribute_tools_ui.AttributeToolsUiModel,
            xforms_ui.XformsUiModel,
            visibility_switch_ui.VisibilitySwitchModel,
            generate_from_ffd_ui.GenerateItemsFromFfdUiModel,
            # eye_view.RigEyeUiModel,
            sa_model.SmartArcsModel,
            curve_script_ui.CurveScriptModel,
        )
        for extra_model in extra_models:
            self.model.extend_model(extra_model())

    def _fill_layout(self):
        self.combo_menu_layout = MenusLayout()
        create_layout = QtWidgets.QVBoxLayout()
        # self.combo_boxes_layout = ComboBoxesLayout(self.model)
        # create_layout.addLayout(self.combo_boxes_layout)
        create_layout.addLayout(ButtonsLayout(self.controller))
        create_layout.addWidget(TabsWidget(self.controller))
        create_layout.addStretch(100)

        self.layout().addLayout(self.combo_menu_layout)
        self.layout().addLayout(create_layout)
        # self.layout().addStretch(100)
