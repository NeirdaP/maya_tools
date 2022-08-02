from smks_core.logging import LOGGER
from qtpy import QtWidgets
from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCDialog
from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCWidget
from smks_core.utils.python.properties import ctrl_property
from supa.lib.py_tools.qt import smart_widgets as sw
from .create_settings_layout import CreationSettingsLayout
from .tabs_widget import TabsWidget
from supa.lib.py_tools.features.rigging_dialog.view.name_input_dialog import \
    RiggingNameInputDialog


class RiggingDialog(AbstractMVCDialog):
    """
    Rigging Dialog
    """
    ui_name = 'rigging_dialog'

    def __init__(self, *args, **kwargs):
        super(RiggingDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        # self.layout().setContentsMargins(0, 0, 0, 0)
        self.widget = RiggingWidget()
        self.layout().addWidget(self.widget)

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


class RiggingWidget(AbstractMVCWidget):
    ui_name = 'rigging_settings_widget'

    def __init__(self, *args, **kwargs):
        super(RiggingWidget, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        self.setWindowIcon(sw.SmartIcon('gears'))
        self.setLayout(QtWidgets.QVBoxLayout())

        self.creation_settings_layout = CreationSettingsLayout()
        # self.menus_layout.subscribe(self.item_type_layout.update)
        self.tab_widget = TabsWidget()

        self.layout().addLayout(self.creation_settings_layout)
        self.layout().addWidget(self.tab_widget)
        self.layout().addStretch()

    def set_controller(self, controller):
        super(RiggingWidget, self).set_controller(controller)
        self.creation_settings_layout.set_controller(controller)
        self.tab_widget.set_controller(controller)

    # def set_create_from_components_controller(self, controller):
    #     self.tab_widget.set_create_from_components_controller(controller)

        # self._initialize()

    # def get_create_from_components_view(self):
    #     return self.tab_widget.get_create_from_components_view()

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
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

    def get_base_name(self, prefilled_name):
        """
        Create a NameInputDialog instance to ask user a name input and
        returns it.
        :param prefilled_name: prefilled name to put in the text line
        :type prefilled_name: str, unicode
        :return: name
        :rtype: str, unicode
        """
        name_dialog = RiggingNameInputDialog(prefilled_name, self)
        if name_dialog.exec_():
            return name_dialog.textValue()
        raise RuntimeError('Cancelled by user.')
