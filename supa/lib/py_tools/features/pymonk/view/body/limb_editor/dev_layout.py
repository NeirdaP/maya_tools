from qtpy.QtWidgets import QGridLayout, QGroupBox, QHBoxLayout
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class DevLayout(QGridLayout):
    """Edit Panel Class."""

    def __init__(self):
        super().__init__()

        self._controller = None

        print_icn = SmartIcon('print')
        select_icn = SmartIcon('select')
        export_icn = SmartIcon('export')
        import_icn = SmartIcon('import')

        kwargs = {'label': False}
        self.print_asset_structure_btn = SmartButton(icon=print_icn, **kwargs)
        self.print_guides_matrix_btn = SmartButton(icon=print_icn, **kwargs)
        self.print_selected_limbs_btn = SmartButton(icon=select_icn, **kwargs)
        self.export_asset_structure_btn = SmartButton(icon=export_icn, **kwargs)
        self.export_preset_btn = SmartButton(icon=export_icn, **kwargs)
        self.import_asset_structure_btn = SmartButton(icon=import_icn, **kwargs)
        self.export_guides_matrix_btn = SmartButton(icon=export_icn, **kwargs)
        self.import_guides_matrix_btn = SmartButton(icon=import_icn, **kwargs)

        self.export_guide_joints_shape_btn = SmartButton(icon=export_icn,
                                                         **kwargs)
        self.import_guide_joints_shape_btn = SmartButton(icon=import_icn,
                                                         **kwargs)

        self.export_anims_shape_btn = SmartButton(icon=export_icn, **kwargs)
        self.import_anims_shape_btn = SmartButton(icon=import_icn, **kwargs)

        settings = (
            ('Asset Structure', (self.export_asset_structure_btn,
                                 self.export_preset_btn,
                                 self.import_asset_structure_btn,
                                 self.print_asset_structure_btn
                                 )
            ),
            ('Guides Placement', (self.export_guides_matrix_btn,
                                  self.import_guides_matrix_btn,
                                  self.print_guides_matrix_btn
                                  )
            ),
            ('Guide Joints Shape', (self.export_guide_joints_shape_btn,
                                    self.import_guide_joints_shape_btn,
                                    )
            ),
            ('Anims Shape', (self.export_anims_shape_btn,
                             self.import_anims_shape_btn,
                             )
            )
        )
        for column, (group_label, widgets) in enumerate(settings):
            group = QGroupBox(group_label)
            group.setLayout(QHBoxLayout())
            for widget in widgets:
                group.layout().addWidget(widget)
            self.addWidget(group, 0, column)

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller
        ctrl = self.controller
        settings = (
            (self.print_asset_structure_btn, ctrl.print_asset_structure),
            (self.print_guides_matrix_btn, ctrl.print_guides_matrix_dict),
            (self.export_asset_structure_btn, ctrl.export_asset_structure),
            (self.export_preset_btn, ctrl.export_preset_from_asset_structure),
            (self.import_asset_structure_btn, ctrl.import_asset_structure),
            (self.export_guides_matrix_btn, ctrl.export_guides_matrix),
            (self.import_guides_matrix_btn, ctrl.import_guides_placement),
            (self.export_guide_joints_shape_btn, ctrl.export_guide_joints_shape),
            (self.import_guide_joints_shape_btn, ctrl.import_guide_joints_shape),
            (self.export_anims_shape_btn, ctrl.export_anims_shape),
            (self.import_anims_shape_btn, ctrl.import_anims_shape),
        )
        for widget, callback in settings:
            widget.subscribe(callback)
