from qtpy import QtWidgets
from supa.lib.py_tools.features.pymonk.view.buttons import YellowButton
from supa.lib.py_tools.qt.smart_widgets import SmartIcon, SmartButton


class DevLayout(QtWidgets.QGridLayout):
    """Edit Panel Class."""

    def __init__(self, *args, **kwargs):
        super(DevLayout, self).__init__(*args, **kwargs)

        self._controller = None

        self.print_asset_structure_button = SmartButton(
            icon=SmartIcon('print'), label=False)
        self.print_guides_matrix_button = SmartButton(
            icon=SmartIcon('print'), label=False)
        self.print_selected_limbs_button = SmartButton(
            icon=SmartIcon('select'), label=False)
        self.export_asset_structure_button = SmartButton(
            icon=SmartIcon('export'), label=False)
        self.export_preset_button = SmartButton(
            icon=SmartIcon('export'), label=False)
        self.import_asset_structure_button = SmartButton(
            icon=SmartIcon('import'), label=False)
        self.export_guides_matrix_button = SmartButton(
            icon=SmartIcon('export'), label=False)
        self.import_guides_matrix_button = SmartButton(
            icon=SmartIcon('import'), label=False)

        widgets = (
            self.export_asset_structure_button,
            self.export_preset_button,
            self.import_asset_structure_button,
            self.print_asset_structure_button,
            self.export_guides_matrix_button,
            self.import_guides_matrix_button,
            self.print_guides_matrix_button,
            self.print_selected_limbs_button,
        )

        settings = (
            ('Asset Structure', (self.export_asset_structure_button,
                                 self.export_preset_button,
                                 self.import_asset_structure_button,
                                 self.print_asset_structure_button
                                 )
             ),
            ('Guides Placement', (self.export_guides_matrix_button,
                                  self.import_guides_matrix_button,
                                  self.print_guides_matrix_button
                                  )
             )
        )
        for column, (group_label, widgets) in enumerate(settings):
            group = QtWidgets.QGroupBox(group_label)
            group.setLayout(QtWidgets.QHBoxLayout())
            for widget in widgets:
                group.layout().addWidget(widget)
            self.addWidget(group, 0, column)

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller
        self.print_asset_structure_button.subscribe(
            self.controller.print_asset_structure)
        self.print_guides_matrix_button.subscribe(
            self.controller.print_guides_matrix_dict)
        self.export_asset_structure_button.subscribe(
            self.controller.export_asset_structure)
        self.export_preset_button.subscribe(
            self.controller.export_preset_from_asset_structure)
        self.import_asset_structure_button.subscribe(
            self.controller.import_asset_structure)
        self.export_guides_matrix_button.subscribe(
            self.controller.export_guides_matrix)
        self.import_guides_matrix_button.subscribe(
            self.controller.import_guides_placement)
