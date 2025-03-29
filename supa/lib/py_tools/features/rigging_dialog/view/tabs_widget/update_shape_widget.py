from pymel.core.nodetypes import Transform
from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QCheckBox,
                            QLabel)

import smks_core.src.maya.nodes.utils
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class UpdateShapeWidget(QWidget):
    """
    UpdateShapeWidget Class.

    Update (add/replace) selected item's shape.
    """
    update_shape_from_preset_clicked = Signal()
    update_shape_with_locator_clicked = Signal()
    update_shape_from_last_selected_clicked = Signal()
    update_shape_from_vertices_clicked = Signal()
    select_cvs_clicked = Signal()
    export_shape_data_clicked = Signal()
    import_shape_data_clicked = Signal()
    replace_shape_changed = Signal(bool)
    controller_changed = Signal(Transform)

    def __init__(self,parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()

        # Replace check Box ---------------------------------------------------
        replace_shape_layout = QHBoxLayout()

        self.replace_shape_check_box = QCheckBox(parent=self)
        self.replace_shape_check_box.stateChanged.connect(
                self.replace_shape_changed.emit)
        self.replace_shape_check_box.setToolTip(
            'Check if you want any previous shape to be removed during the '
            'update\nUncheck if you want to keep previous shape during the '
            'update')


        replace_shape_layout.addWidget(self.replace_shape_check_box)
        replace_shape_layout.addWidget(QLabel('Replace Shape'))
        replace_shape_layout.addStretch()
        # ----------------------------------------------------------------------

        # From options Layout -------------------------------------------------
        from_options_layout = QHBoxLayout()

        controller_holder = ItemInputWidget(icon='target',
                                            item_type='controller')
        controller_holder.items_changed.connect(self.controller_changed.emit)

        from_shape_preset_btn = SmartButton(icon=SmartIcon('shapes'))
        from_shape_preset_btn.clicked.connect(
                self.update_shape_from_preset_clicked.emit)
        from_shape_preset_btn.setToolTip('Update shape from selected Shape '
                                         'Preset.')

        with_locator_shape_btn = SmartButton(icon=SmartIcon('locator'))
        with_locator_shape_btn.clicked.connect(
                self.update_shape_with_locator_clicked.emit)
        with_locator_shape_btn.setToolTip('Update shape with locator shape.')

        from_last_selected_btn = SmartButton(icon=SmartIcon('shapes'))
        from_last_selected_btn.clicked.connect(
                self.update_shape_from_last_selected_clicked.emit)
        with_locator_shape_btn.setToolTip('Update shape with shape copy from '
                                          'last selected item.')

        from_selected_vertices_btn = SmartButton(icon=SmartIcon('switch'))
        from_selected_vertices_btn.clicked.connect(
                self.update_shape_from_vertices_clicked.emit)
        from_selected_vertices_btn.setToolTip('Update shape from selected '
                                              'vertices (selection order '
                                              'matters to draw the shape)')

        settings = ((from_shape_preset_btn, with_locator_shape_btn,
                     from_last_selected_btn),
                    (controller_holder, from_selected_vertices_btn))
        for widgets in settings:
            group_layout = QVBoxLayout()
            group_layout.setContentsMargins(0, 0, 0, 0)
            for widget in widgets:
                group_layout.addWidget(widget)
            from_options_layout.addLayout(group_layout)
        # ---------------------------------------------------------------------

        select_cvs_btn = SmartButton(icon='copy_cv_position')
        select_cvs_btn.clicked.connect(self.select_cvs_clicked.emit)
        select_cvs_btn.setToolTip('Select CVs from selected '
                                         'Nurbs curves transforms')
        h_layout = QHBoxLayout()

        export_shape_data_btn = SmartButton(icon='shape_export')
        export_shape_data_btn.clicked.connect(
                self.export_shape_data_clicked.emit)
        export_shape_data_btn.setToolTip('Export shape data')

        import_shape_data_btn = SmartButton(icon='shape_import')
        import_shape_data_btn.clicked.connect(
                self.import_shape_data_clicked.emit)
        import_shape_data_btn.setToolTip('Import shape data')

        h_layout.addWidget(export_shape_data_btn)
        h_layout.addWidget(import_shape_data_btn)

        main_layout.addLayout(replace_shape_layout)
        main_layout.addLayout(from_options_layout)
        main_layout.addWidget(select_cvs_btn)
        main_layout.addLayout(h_layout)
        main_layout.addStretch()

        self.setLayout(main_layout)

    def set_controller(self, controller):
        raise DeprecationWarning('Please use signals instead')
        self.replace_shape_check_box.setChecked(self.replace_shape)
        self.replace_shape_check_box.stateChanged.connect(
            self.controller.set_replace_shape)
        # self.reverse_axis_combo_box.currentIndexChanged[str].connect(
        #     self.controller.set_reverse_axis_combo_box)
        # self.replace_shapes_btn.subscribe(self.controller.replace_shapes)

        # self.from_shape_preset_btn.subscribe(
        #     self.controller.update_shape_from_shape_preset)
        self._with_locator_shape_btn.subscribe(
            self.controller.update_shape_with_locator_shape)
        self._from_last_selected_btn.subscribe(
            self.controller.update_shape_from_last_selected)
        self._from_selected_vertices_btn.subscribe(
            self.controller.update_shape_from_selected_vertices)
        self._select_cvs_btn.subscribe(
            smks_core.src.maya.nodes.utils.select_cvs)
        self.export_shape_data_btn.subscribe(
            smks_core.src.maya.nodes.utils.export_shape_data_from_selection)
        self.import_shape_data_btn.subscribe(self.controller.import_shape_data)
