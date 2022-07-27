"""Rigging Panel View."""
from smks_core.logging import LOGGER, SPACE
from qtpy import QtWidgets
from smks_core.utils.maya import selection
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt.input_dialogs.bank import NameInputDialog
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt.dialogs import shape_tools_dialog
from supa.lib.py_tools.qt.widgets import create_from_loops_widget
from supa.lib.py_tools.qt.widgets import rig_fk_ui
from supa.lib.py_tools.qt.widgets import rig_wheel_ui
from supa.lib.py_tools.qt.widgets import constraint_switch_ui
from supa.lib.py_tools.qt.widgets import update_shape_ui
from supa.lib.py_tools.qt.widgets import rig_selected_ui
from supa.lib.py_tools.qt.widgets import curve_tools_ui
from supa.lib.py_tools.qt.widgets import bend_tools, xforms_ui
from supa.lib.py_tools.qt.widgets import visibility_switch_ui
from supa.lib.py_tools.qt.widgets import generate_from_ffd_ui
from supa.lib.py_tools.qt.widgets import curve_script_ui
from supa.lib.py_tools.qt.layouts import combo_menu_layouts as cml
from supa.lib.py_tools.qt.layouts import shape_scale_layout
from supa.lib.py_tools.features.smart_arcs import sa_model
from supa.lib.py_tools.features.smart_arcs import sa_view


class MenusLayout(QtWidgets.QVBoxLayout):
    def __init__(self, controller, *args, **kwargs):
        super(MenusLayout, self).__init__(*args, **kwargs)
        self.controller = controller
        self.setContentsMargins(0, 0, 0, 0)
        self.transform_type_layout = cml.TransformTypeComboMenuLayout()
        self.shape_type_layout = cml.ShapeTypeComboMenuLayout()
        self.shape_preset_layout = cml.ShapePresetComboMenuLayout()
        self.main_axis_layout = cml.AxisComboMenuLayout(menu_name='Aim',
                                                        tooltip='Choose aim '
                                                                'axis')
        self.up_axis_layout = cml.AxisComboMenuLayout(menu_name='Up',
                                                      tooltip='Choose up axis')

        # Make preset_layout subscribe to shape_type_layout to update when
        # the later is triggered
        self.shape_type_layout.subscribe(self._update_preset_layout)

        self.shape_scale_layout = shape_scale_layout.ShapeScaleLayout(
            self.controller)
        self.rig_mode_layout = cml.RigModeComboMenuLayout()
        self.naming_convention_layout = cml.NamingConventionComboMenuLayout()

        menu_layout = QtWidgets.QGridLayout()
        menu_layout.addLayout(self.transform_type_layout, 0, 0)
        menu_layout.addLayout(self.shape_type_layout, 0, 1)
        menu_layout.addLayout(self.shape_preset_layout, 0, 2)
        menu_layout.addLayout(self.main_axis_layout, 0, 3)
        menu_layout.addLayout(self.up_axis_layout, 0, 4)
        menu_layout.addLayout(self.rig_mode_layout, 0, 5)
        menu_layout.addLayout(self.naming_convention_layout, 0, 6)

        self.addLayout(menu_layout)
        self.addLayout(self.shape_scale_layout)
        # self.addStretch()

    @property
    def transform_type(self):
        LOGGER.debug('transform_type: {}'.format(
            self.transform_type_layout.get()))
        return self.transform_type_layout.get()

    @property
    def shape_type(self):
        LOGGER.debug('shape_type: {}'.format(self.shape_type_layout.get()))
        return self.shape_type_layout.get()

    @property
    def shape_preset(self):
        LOGGER.debug(
            'shape_preset: {}'.format(self.shape_preset_layout.get()))
        return self.shape_preset_layout.get()

    @property
    def main_axis(self):
        LOGGER.debug('main_axis: {}'.format(self.main_axis_layout.get()))
        return self.main_axis_layout.get()

    @property
    def up_axis(self):
        LOGGER.debug('up_axis: {}'.format(self.up_axis_layout.get()))
        return self.up_axis_layout.get()

    @property
    def scale(self):
        return self.shape_scale_layout.scale

    @property
    def naming_convention(self):
        LOGGER.debug('naming_convention: {}'.format(
            self.naming_convention_layout.get()))
        return self.naming_convention_layout.get()

    @property
    def rig_mode(self):
        LOGGER.debug('rig_mode: {}'.format(self.rig_mode_layout.get()))
        return self.rig_mode_layout.get()

    def subscribe(self, callback):
        for layout in (self.transform_type_layout, self.shape_type_layout):
            layout.subscribe(callback)

    def initialize_shape_type(self, *args, **kwargs):
        self.shape_type_layout.initialize(*args, **kwargs)

    def initialize_main_axis(self, *args, **kwargs):
        self.main_axis_layout.initialize(*args, **kwargs)

    def initialize_up_axis(self, *args, **kwargs):
        self.up_axis_layout.initialize(*args, **kwargs)

    def _update_preset_layout(self):
        LOGGER.info('Updating self.shape_preset_layout')
        LOGGER.info('Updating self.shape_type: {}'.format(self.shape_type))
        state = self.shape_type =='nurbsCurve'
        LOGGER.info('state: {}'.format(state))
        self.shape_preset_layout.set_widgets_enabled(state)


class ButtonsLayout(QtWidgets.QGridLayout):
    def __init__(self, controller, *args, **kwargs):
        super(ButtonsLayout, self).__init__(*args, **kwargs)
        self.controller = controller
        settings = (
            (self._create, 5, -1),
            (self._create_multiple, 5, -1),
            (self._set_color, 0, False),
            (self.controller.resize, 0, False),
        )
        for column, (callback, stretch_value, label) in enumerate(settings):
            LOGGER.debug('callback: {}'.format(callback))
            LOGGER.debug('label: {}'.format(label))
            button = sw.SmartButton(callback, label=label)
            self.addWidget(button, 0, column)
            self.setColumnStretch(column, stretch_value)

    @decorators.notify_user
    def _set_color(self):
        self.controller.set_color()

    @decorators.notify_user
    def _create(self):
        """Create items."""
        self.controller.create_items()

    @decorators.notify_user
    def _create_multiple(self):
        """Create items."""
        self.controller.create_multiple_items()


class ItemTypeLayout(QtWidgets.QGridLayout):
    def __init__(self, controller, *args, **kwargs):
        super(ItemTypeLayout, self).__init__(*args, **kwargs)
        self.controller = controller
        self._item_type_combo_box = QtWidgets.QComboBox()
        self.items = ['None', 'Auto', 'Custom']
        self._item_type_combo_box.addItems(self.items)
        self._item_type_combo_box.setCurrentIndex(1)
        self._item_type_combo_box.setToolTip(
            'Automatically add a item_type to newly created items')
        self._item_type_combo_box.activated.connect(self.update)
        # self._item_type_combo_box.setChecked(True)
        self._item_type_line_edit = QtWidgets.QLineEdit()
        self._item_type_particle_line_edit = QtWidgets.QLineEdit()

        settings = [
            ('Naming Mode', self._item_type_combo_box),
            ('Item Type', self._item_type_line_edit),
            ('Item Type Particle', self._item_type_particle_line_edit),
        ]
        for column, (label, widget) in enumerate(settings):
            for row in range(2):
                self.addWidget(
                    widget if row else QtWidgets.QLabel(label), row, column)
        # self.addWidget(QtWidgets.QLabel('Naming Mode'), 0, 0)
        # self.addWidget(self._item_type_combo_box, 1, 0)
        # self.addWidget(QtWidgets.QLabel('Item Type'), 0, 1)
        # self.addWidget(self._item_type_line_edit, 1, 1)
        # self.addWidget(QtWidgets.QLabel('Item Type Particle'), 0, 2)
        # self.addWidget(self._item_type_particle_line_edit, 1, 2)

    @property
    def auto_item_type(self):
        return self._item_type_combo_box.currentIndex()

    @property
    def custom_item_type(self):
        return self._item_type_particle_line_edit.text()

    def update(self):
        current_index = self._item_type_combo_box.currentIndex()
        if current_index == 0:
            self._item_type_line_edit.setText('')
            self._item_type_particle_line_edit.setText('')
        elif current_index == 1:
            self._item_type_line_edit.setText(self.controller.get_item_type())
            self._item_type_particle_line_edit.setText(
                self.controller.get_item_type_particle())
        else:
            self._item_type_line_edit.setText('')
            self._item_type_particle_line_edit.setText('')

        self._item_type_particle_line_edit.setEnabled(current_index == 2)


class TabsWidget(QtWidgets.QTabWidget):
    def __init__(self, controller, *args, **kwargs):
        super(TabsWidget, self).__init__(*args, **kwargs)
        self.controller = controller
        feature_settings = (
            (rig_selected_ui.RigSelectedUi, 'rig'),
            (create_from_loops_widget.CreateFromLoopsWidget, 'loops'),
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
        for i, (feature, icon_name) in enumerate(feature_settings):
            widget = self.add_widget(feature, icon_name, i)
            if isinstance(widget, sa_view.SmartArcsView):
                self.smart_arc_view_widget = widget
            elif isinstance(widget, update_shape_ui.UpdateShapeUi):
                self.update_shape_ui = widget
            elif isinstance(widget, rig_selected_ui.RigSelectedUi):
                self.rig_selected_ui = widget
        LOGGER.info('self.update_shape_ui: {}'.format(self.update_shape_ui))

    @property
    def replace_shape(self):
        return self.update_shape_ui.replace_shape

    @property
    def auto_up_axis(self):
        return self.rig_selected_ui.auto_up_axis

    def add_widget(self, feature, icon_name, i):
        container = QtWidgets.QWidget()
        container_layout = QtWidgets.QHBoxLayout()
        container.setLayout(container_layout)
        # LOGGER.info('feature: {}'.format(feature.__name__))
        widget = feature(self.controller)
        # label = utils.get_tool_tip(feature)
        LOGGER.debug('{}icon_name: {}'.format(SPACE * 2, icon_name))
        icon = sw.SmartIcon(icon_name)
        LOGGER.debug('{}widget: {}'.format(SPACE * 3, widget))
        LOGGER.debug('{}icon: {}'.format(SPACE * 3, icon))
        LOGGER.debug('{}icon_name: {}'.format(SPACE * 3, icon_name))
        container_layout.addWidget(widget)
        container_layout.addStretch()
        self.addTab(container, icon, '')
        self.setTabToolTip(i, utils.get_tool_tip(widget))
        return widget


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

        self.combo_menu_layout = MenusLayout(self.controller)
        create_layout = QtWidgets.QVBoxLayout()
        create_layout.addLayout(ButtonsLayout(self.controller))

        self.settings_layout = ItemTypeLayout(self.controller)
        create_layout.addLayout(self.settings_layout)

        self.combo_menu_layout.subscribe(self.settings_layout.update)

        self.tab_widget = TabsWidget(self.controller)
        create_layout.addWidget(self.tab_widget)
        create_layout.addStretch(100)

        self.layout().addLayout(self.combo_menu_layout)
        self.layout().addLayout(create_layout)

        LOGGER.debug('Rigging Panel Succesfully Loaded.')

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
    def main_axis(self):
        return self.combo_menu_layout.main_axis

    @property
    def up_axis(self):
        return self.combo_menu_layout.up_axis

    @property
    def naming_convention(self):
        return self.combo_menu_layout.naming_convention
        # return self.combo_boxes_layout.naming_convention

    @property
    def rig_mode(self):
        return self.combo_menu_layout.rig_mode
        # return self.combo_boxes_layout.rig_mode

    @property
    def auto_item_type(self):
        return self.settings_layout.auto_item_type

    @property
    def custom_item_type(self):
        return self.settings_layout.custom_item_type

    @property
    def auto_color(self):
        return True

    @property
    def replace_shape(self):
        return self.tab_widget.replace_shape

    @property
    def scale(self):
        return self.combo_menu_layout.scale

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
    def initialize_shape_type(self, *args, **kwargs):
        self.combo_menu_layout.initialize_shape_type(*args, **kwargs)

    def initialize_main_axis(self, *args, **kwargs):
        self.combo_menu_layout.initialize_main_axis(*args, **kwargs)

    def initialize_up_axis(self, *args, **kwargs):
        self.combo_menu_layout.initialize_main_axis(*args, **kwargs)

    def _update_model(self):
        extra_models = (
            create_from_loops_widget.GenerateFromLoopsModel,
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
