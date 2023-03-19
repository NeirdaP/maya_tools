from qtpy import QtWidgets
from supa.lib.py_tools.features.pymonk.view.buttons import YellowButton
from supa.lib.py_tools.qt.smart_widgets import SmartIcon, SmartButton


class DevPanel(QtWidgets.QGroupBox):
    """Edit Panel Class."""

    def __init__(self, *args, **kwargs):
        super(DevPanel, self).__init__('Dev', *args, **kwargs)

        self._controller = None

        self.setCheckable(True)
        self.setChecked(True)
        self.setLayout(QtWidgets.QGridLayout())

        self.print_asset_structure_button = SmartButton(icon=SmartIcon('print'),
                                                        label=False)
        self.print_guides_matrix_button = SmartButton(icon=SmartIcon('print'),
                                                      label=False)
        self.print_selected_limbs_button = SmartButton(icon=SmartIcon('select'),
                                                       label=False)
        self.export_asset_structure_button = SmartButton(icon=SmartIcon('export'),
                                                         label=False)
        self.import_asset_structure_button = SmartButton(icon=SmartIcon('import'),
                                                         label=False)
        self.export_guides_matrix_button = SmartButton(icon=SmartIcon('export'),
                                                       label=False)
        self.import_guides_matrix_button = SmartButton(icon=SmartIcon('import'),
                                                       label=False)
        # self.print_nodes_button = SmartButton(icon=SmartIcon('node'),
        #                                       label=False)
        # self.apply_default_config_button = SmartButton(icon=SmartIcon('none'),
        #                                                label=False)
        # self.print_ancestors_button = SmartButton(icon=SmartIcon('ancestor'),
        #                                           label=False)

        dev_settings = (
            self.export_asset_structure_button,
            self.import_asset_structure_button,
            self.print_asset_structure_button,
            self.export_guides_matrix_button,
            self.import_guides_matrix_button,
            self.print_guides_matrix_button,
            self.print_selected_limbs_button,
            # self.print_nodes_button,
            # self.apply_default_config_button,
            # self.print_ancestors_button
        )
        row = 0
        col = 0
        for widget in dev_settings:
            self.layout().addWidget(widget, row, col)
            if col < 2:
                col += 1
            else:
                row += 1
                col = 0

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller
        self.print_asset_structure_button.subscribe(
            self.controller.asset_controller.print_asset_structure)
        self.print_guides_matrix_button.subscribe(
            self.controller.asset_controller.print_guides_matrix_dict)
        self.export_asset_structure_button.subscribe(
            self.controller.asset_controller.export_asset_structure)
        self.import_asset_structure_button.subscribe(
            self.controller.asset_controller.import_asset_structure)
        self.export_guides_matrix_button.subscribe(
            self.controller.asset_controller.export_guides_matrix)
        self.import_guides_matrix_button.subscribe(
            self.controller.asset_controller.import_guides_matrix)

        # self.print_selected_limbs_button.subscribe(
        #     self.controller.asset_controller.)
        # self.print_nodes_button.subscribe(
        #     self.controller.asset_controller.)
        # self.apply_default_config_button.subscribe(
        #     self.controller.asset_controller.)
        # self.print_ancestors_button.subscribe(
        #     self.controller.asset_controller.)

    def _print_selected_limbs(self):
        """Print the list of selected limbs in the graph."""
        self.controller.print_selected_limbs()

    def _print_nodes(self):
        """Print the list of all the nodes registered in the graph."""
        self.controller.print_nodes()

    def _apply_default_config(self):
        """Apply default config (root only) to current character."""
        self.controller.apply_default_hierarchy_config()

    def _print_ancestors(self):
        """Print Selected Limb's ancestors."""
        self.controller.print_ancestors()
