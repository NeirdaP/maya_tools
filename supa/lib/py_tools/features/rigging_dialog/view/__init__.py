from smks_core.logging import LOGGER, SPACE
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from smks_core.utils.python.properties import ctrl_property
from supa.lib.py_tools.qt import smart_widgets as sw
from .menus_layout import MenusLayout
from .item_type_layout import ItemTypeLayout
from .tabs_widget import TabsWidget


class RiggingDialog(MayaDockableDialog):
    """
    Rigging Dialog
    """
    ui_name = 'rigging_dialog'

    def __init__(self, *args, **kwargs):
        super(RiggingDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = RiggingSettingsWidget()
        self.layout().addWidget(self.widget)

    def set_controller(self, controller):
        self.widget.set_controller(controller)

    def set_create_from_components_controller(self, controller):
        self.widget.set_create_from_components_controller(controller)

    def get_create_from_components_view(self):
        return self.widget.get_create_from_components_view()

    def get_base_name(self, *args, **kwargs):
        """

        :param args:
        :type args:
        :param kwargs:
        :type kwargs:
        :return:
        :rtype:
        """
        return self.widget.get_base_name(*args, **kwargs)


class RiggingSettingsWidget(MayaDockableDialog):
    ui_name = 'rigging_settings_widget'

    def __init__(self, *args, **kwargs):
        super(RiggingSettingsWidget, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self._controller = None

        self.setWindowIcon(sw.SmartIcon('gears'))
        self.setLayout(QtWidgets.QVBoxLayout())

        self.menus_layout = MenusLayout()
        create_layout = QtWidgets.QVBoxLayout()

        self.item_type_layout = ItemTypeLayout()
        create_layout.addLayout(self.item_type_layout)

        # self.menus_layout.subscribe(self.item_type_layout.update)

        self.tab_widget = TabsWidget()
        create_layout.addWidget(self.tab_widget)
        create_layout.addStretch(100)

        self.layout().addLayout(self.menus_layout)
        self.layout().addLayout(create_layout)

        LOGGER.debug('Rigging Panel Succesfully Loaded.')

    def set_controller(self, controller):
        LOGGER.info('Setting controller: {} on {}'.format(controller, self))
        self._controller = controller
        self.menus_layout.set_controller(self.controller)
        self.item_type_layout.set_controller(self.controller)

    def set_create_from_components_controller(self, controller):
        self.tab_widget.set_create_from_components_controller(controller)

        # self._initialize()

    def get_create_from_components_view(self):
        return self.tab_widget.get_create_from_components_view()

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def controller(self):
        return self._controller

    selected_items = ctrl_property('selected_items')
    transform_type = ctrl_property('transform_type')
    shape_type = ctrl_property('shape_type')
    shape_preset = ctrl_property('shape_preset')
    main_axis = ctrl_property('main_axis')
    up_axis = ctrl_property('up_axis')
    naming_convention = ctrl_property('naming_convention')
    rig_mode = ctrl_property('rig_mode')
    auto_item_type = ctrl_property('auto_item_type')
    custom_item_type = ctrl_property('custom_item_type')
    auto_color = ctrl_property('auto_color')
    replace_shape = ctrl_property('replace_shape')
    scale = ctrl_property('scale')
    base_name = ctrl_property('base_name')
    selected_transforms = ctrl_property('selected_transforms')

    #  __                  __        __        __
    # /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
    # \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/
    def initialize_shape_type(self, *args, **kwargs):
        self.combo_menu_layout.initialize_shape_type(*args, **kwargs)

    def initialize_main_axis(self, *args, **kwargs):
        self.combo_menu_layout.initialize_main_axis(*args, **kwargs)

    def initialize_up_axis(self, *args, **kwargs):
        self.combo_menu_layout.initialize_main_axis(*args, **kwargs)
