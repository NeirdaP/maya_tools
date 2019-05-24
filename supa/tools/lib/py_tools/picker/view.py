from qtpy import QtWidgets, QtCore
from supa.tools.lib.py_tools.ui.templates import dockable_ui
from supa.tools.lib.py_tools.picker import picker_graph
from supa.tools.lib.py_tools.qt import style
from supa.tools.lib.py_tools.ui.tools import ui_tools

reload(dockable_ui)
reload(picker_graph)
reload(style)
reload(ui_tools)


class InputDialog(QtWidgets.QInputDialog):
    def __init__(self, label=None, text=None, parent=None):
        super(InputDialog, self).__init__(parent=parent)
        if label:
            self.setLabelText(label)
        if text:
            self.setTextValue(text)


class View(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'picker_view'

    def __init__(self, control_center, model, parent=None):

        super(View, self).__init__(parent=parent)
        self.control_center = control_center
        self.model = model

        # Qt ##################################################################
        layout = QtWidgets.QVBoxLayout()

        # Top Menu ------------------------------------------------------------
        menu_layout = QtWidgets.QHBoxLayout()
        menu_layout.setContentsMargins(0, 0, 0, 0)

        settings_layout = QtWidgets.QVBoxLayout()
        # Asset Settings ------------------------------------------------------
        asset_layout = QtWidgets.QHBoxLayout()

        update_assets_button = QtWidgets.QPushButton('Update Assets')
        update_assets_button.setToolTip(
            'Get every assets found from the current scene and add them to the'
            ' Selectable Assets list')
        update_assets_button.setMaximumWidth(80)
        update_assets_button.clicked.connect(
            self.control_center.update_assets_list)

        self.assets_combo_box = QtWidgets.QComboBox()
        self.assets_combo_box.setToolTip('Selected Asset')
        self.assets_combo_box.activated.connect(
            self.control_center.assets_combo_box_activated)

        asset_layout.addWidget(update_assets_button)
        asset_layout.addWidget(self.assets_combo_box)
        # ----------------------------------------------------------------------
        settings_layout.addLayout(asset_layout)

        # Name Pattern Settings -----------------------------------------------
        name_pattern_layout = QtWidgets.QHBoxLayout()

        callback = self.control_center.reset_name_pattern_button_clicked
        self.reset_name_pattern_button = QtWidgets.QPushButton('Name Pattern')
        self.reset_name_pattern_button.setToolTip(
            ui_tools.get_tool_tip(callback))
        self.reset_name_pattern_button.clicked.connect(callback)

        name_pattern_layout.addWidget(self.reset_name_pattern_button)
        elements = (
            self.control_center.update_model_prefix,
            '*',
            self.control_center.update_model_suffix
        )
        lines = []
        for element in elements:
            if type(element) is str:
                widget = QtWidgets.QLabel(element)
            else:
                tooltip = element.__name__.split('_')[0].capitalize()
                widget = QtWidgets.QLineEdit()
                widget.setAlignment(QtCore.Qt.AlignCenter)
                widget.textChanged.connect(element)
                widget.setToolTip(tooltip)
                lines.append(widget)
            name_pattern_layout.addWidget(widget)
        self.prefix_line, self.suffix_line = lines
        # ----------------------------------------------------------------------
        settings_layout.addLayout(name_pattern_layout)

        # Load Character Controllers Button -----------------------------------
        callback = (
            self.control_center.load_character_controllers_button_clicked)
        load_character_controllers_button = QtWidgets.QPushButton(
            'Load Character Controllers')
        load_character_controllers_button.setToolTip(
            ui_tools.get_tool_tip(callback))
        load_character_controllers_button.setStyleSheet(
            style.Style.get_style(
                bg_color='green', text_color='dark grey', font='bold'))
        load_character_controllers_button.clicked.connect(callback)
        size_policy = QtWidgets.QSizePolicy()
        size_policy.setVerticalPolicy(QtWidgets.QSizePolicy.Preferred)
        load_character_controllers_button.setSizePolicy(size_policy)
        # load_character_controllers_button.setMaximumWidth(150)
        # ----------------------------------------------------------------------

        menu_layout.addLayout(settings_layout)
        menu_layout.addWidget(load_character_controllers_button)
        layout.addLayout(name_pattern_layout)
        # ----------------------------------------------------------------------

        # Middle Graph --------------------------------------------------------
        self.graph = picker_graph.PickerGraph(control_center)
        # ----------------------------------------------------------------------

        # Bottom Menu ---------------------------------------------------------
        view_menu_layout = QtWidgets.QHBoxLayout()
        view_menu_layout.setContentsMargins(0, 0, 0, 0)

        buttons_menu_layout = QtWidgets.QHBoxLayout()
        buttons_menu_layout.setContentsMargins(0, 0, 0, 0)

        # Graph Option CheckBoxes ---------------------------------------------
        callbacks = (
            self.control_center.display_landmarks,
            self.control_center.ignore_empty_rows,
            self.control_center.ignore_empty_columns
        )
        checkboxes_layout = QtWidgets.QHBoxLayout()
        checkboxes = []
        for callback in callbacks:
            checkbox_layout = QtWidgets.QHBoxLayout()
            name_parts = callback.__name__.split('_')
            nice_name = ' '.join([n.capitalize() for n in name_parts])
            landmarks_label = QtWidgets.QLabel(nice_name)
            checkbox = QtWidgets.QCheckBox()
            checkbox.setChecked(True)
            checkbox.stateChanged.connect(callback)
            checkbox_layout.addWidget(checkbox)
            checkbox_layout.addWidget(landmarks_label)
            checkbox_layout.addStretch()
            checkboxes_layout.addLayout(checkbox_layout)
            checkboxes.append(checkbox)
        self.landmarks_checkbox = checkboxes[0]
        self.ignore_empty_rows_checkbox = checkboxes[1]
        self.ignore_empty_columns_checkbox = checkboxes[2]

        view_menu_layout.addLayout(checkboxes_layout)

        # Graph Buttons -------------------------------------------------------
        callbacks = (
            self.graph.fit_view,
            self.graph.select_loaded_controllers,
        )
        for callback in callbacks:
            name_parts = callback.__name__.split('_')
            nice_name = ' '.join([p.capitalize() for p in name_parts])
            button = QtWidgets.QPushButton(nice_name)
            button.clicked.connect(callback)
            if callback.__doc__:
                button.setToolTip(ui_tools.get_tool_tip(callback))
            view_menu_layout.addWidget(button)
        # ----------------------------------------------------------------------

        #     Buttons from control_center callbacks
        callbacks = (
            self.control_center.select_anim_curves_button_clicked,
            self.control_center.reset_selected_button_clicked,
            self.control_center.select_all_controllers_button_clicked,
        )
        for callback in callbacks:
            name_parts = callback.__name__.split('_')[:-2]
            nice_name = ' '.join([p.capitalize() for p in name_parts])
            button = QtWidgets.QPushButton(nice_name)
            button.clicked.connect(callback)
            if callback.__doc__:
                button.setToolTip(ui_tools.get_tool_tip(callback))
            buttons_menu_layout.addWidget(button)
        # ----------------------------------------------------------------------

        layout.addLayout(menu_layout)
        layout.addWidget(self.graph)
        layout.addLayout(view_menu_layout)
        layout.addLayout(buttons_menu_layout)

        # Dev Layout
        # dev_layout = QtWidgets.QHBoxLayout()
        # callbacks = (
        #     self.control_center.load_custom_grid,
        #     self.control_center.empty_selected_cells,
        #     self.control_center.print_empty_rows,
        #     self.control_center.print_empty_columns,
        #     self.control_center.delete_empty_rows,
        #     self.control_center.delete_empty_columns
        # )
        # for callback in callbacks:
        #     button = QtWidgets.QPushButton(callback.__name__)
        #     button.setToolTip(ui_tools.get_tool_tip(callback))
        #     button.clicked.connect(callback)
        #     dev_layout.addWidget(button)

        # layout.addLayout(dev_layout)

        self.setLayout(layout)

        self.resize(400, 400)
        #######################################################################

    def initialize(self):
        self.prefix_line.setText(self.model.prefix)
        self.suffix_line.setText(self.model.suffix)
        self.graph.initialize()
        self.ignore_empty_rows_checkbox.setChecked(self.model.simplify_rows)
        self.ignore_empty_columns_checkbox.setChecked(
            self.model.simplify_columns)
