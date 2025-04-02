from qtpy.QtWidgets import QGroupBox, QGridLayout, QWidget, QVBoxLayout
from qtpy.QtCore import Qt

from supa.lib.py_tools.features.pymonk.views.blocks._abstract_buttons_widget import (
    AbstractButtonsWidget)
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ButtonsWidget(AbstractButtonsWidget):
    """Edit Panel Class."""

    def __init__(self):
        super().__init__()
        self._controller = None

        grid_layout = QGridLayout()

        select_icn = SmartIcon('select')

        self.print_asset_structure_btn = self._get_button(self.print_icn)
        self.print_selected_limbs_btn = self._get_button(select_icn)

        # Asset Structure
        self.export_asset_structure_btn = self._get_button(self.export_icn)
        self.import_asset_structure_btn = self._get_button(self.import_icn)

        self.export_guides_matrix_btn = self._get_button(self.export_icn)
        self.import_guides_matrix_btn = self._get_button(self.import_icn)

        self.export_guide_joints_shape_btn = self._get_button(self.export_icn)
        self.import_guide_joints_shape_btn = self._get_button(self.import_icn)

        self.export_anims_shape_btn = self._get_button(self.export_icn)
        self.import_anims_shape_btn = self._get_button(self.import_icn)

        self.mass_export_skin_button = self._get_button(self.export_icn)
        self.mass_import_skin_button = self._get_button(self.import_icn)

        # display_mode_layout = QHBoxLayout()
        # display_mode_layout.setContentsMargins(0, 0, 0, 0)
        # display_mode_layout.addWidget(self.limbs_mode_btn)
        # display_mode_layout.addWidget(self.guides_mode_btn)
        # display_mode_layout.addWidget(self.anim_mode_btn)

        settings = (('Limbs', (self.export_asset_structure_btn,
                               self.import_asset_structure_btn)),
                    ('Guides', (self.export_guides_matrix_btn,
                                self.import_guides_matrix_btn)),
                    ('Guide Shapes', (self.export_guide_joints_shape_btn,
                                      self.import_guide_joints_shape_btn)),
                    ('Anims Shape', (self.export_anims_shape_btn,
                                     self.import_anims_shape_btn)),
                    ('Skin Weights', (self.mass_export_skin_button,
                                      self.mass_import_skin_button)))
        for column, (group_label, buttons) in enumerate(settings):
            widget = QWidget(parent=self)
            section_layout = QVBoxLayout()
            section_layout.setContentsMargins(0, 0, 0, 0)

            widget.setLayout(section_layout)
            group = QGroupBox(group_label, parent=self)
            group.setAlignment(Qt.AlignCenter)
            section_layout.addWidget(group)
            group_layout = QVBoxLayout()
            group_layout.setContentsMargins(0, 0, 0 ,0)
            group.setLayout(group_layout)
            for button in buttons:
                group_layout.addWidget(button)
            grid_layout.addWidget(widget, 0, column)

        # self.layout().addLayout(display_mode_layout)
        self.layout().addLayout(grid_layout)


    @property
    def controller(self):
        return self._controller

    def set_controller(self, ctrl):
        """
        TODO - Remove later
        Args:
            ctrl:

        Returns:

        """
        raise DeprecationWarning('Please use signals instead')

        # settings = {
        #     self.limbs_mode_btn : ctrl.set_limbs_mode,
        #     self.guides_mode_btn: ctrl.set_guides_mode,
        #     self.anim_mode_btn  : ctrl.set_animation_mode,
        # }
        # for widget, callback in settings.items():
        #     widget.clicked.connect(callback)

        settings = {
            self.export_asset_structure_btn: ctrl.export_asset_structure,
            self.import_asset_structure_btn: ctrl.import_asset_structure,

            self.export_guides_matrix_btn: ctrl.export_guides_matrix,
            self.import_guides_matrix_btn: ctrl.import_guides_placement,

            self.export_guide_joints_shape_btn: ctrl.export_guide_joints_shape,
            self.import_guide_joints_shape_btn: ctrl.import_guide_joints_shape,

            self.export_anims_shape_btn: ctrl.export_anims_shape,
            self.import_anims_shape_btn: ctrl.import_anims_shape,

            self.mass_import_skin_button: ctrl.import_skin_weight_on_selected,
            self.mass_export_skin_button: ctrl.export_skin_weights_from_selected,
        }
        for widget, callback in settings.items():
            widget.subscribe(callback)
