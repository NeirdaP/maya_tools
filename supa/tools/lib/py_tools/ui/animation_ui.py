import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt.templates import extendable_model, dockable_ui
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.ui.blocs import tangent_ui, time_offset_ui
from supa.tools.lib.py_tools.maya import animation, create_items, selection
from supa.tools.lib.py_tools.rigging import rig_tools

reload(extendable_model)
reload(dockable_ui)
reload(ressources_manager)
reload(animation)
reload(create_items)
reload(selection)
reload(rig_tools)
reload(tangent_ui)
reload(time_offset_ui)


class AnimationUiModel(extendable_model.ExtendableModel):
    def __init__(self):
        super(AnimationUiModel, self).__init__()

        self.used_selected_mode = 0
        self.allow_inter_frames = False
        self.old_frame = 1
        self.new_frame = 1


class AnimationUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'animation_ui'

    def __init__(self, model, parent=None):
        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        self.model = model

        super(AnimationUi, self).__init__(parent=parent)

        # Model extend
        self.model.extend_model(time_offset_ui.TimeOffsetUiModel())

        # Qt
        layout = QtWidgets.QVBoxLayout()

        labels = ('Select', 'Create')
        settings = {
            'Select': (
                self.select_all_anim_curves,
            ),
            'Create': (
                self.create_snapped_locators,
                self.create_snapped_controllers
            )
        }
        group_layouts = []
        for group_label in labels:
            callbacks = settings.get(group_label)
            group_box = QtWidgets.QGroupBox(group_label)
            group_layout = QtWidgets.QVBoxLayout()
            group_box.setLayout(group_layout)
            for callback in callbacks:
                name_parts = callback.__name__.split('_')
                nice_parts = [
                    p.capitalize() for p in name_parts]
                nice_name = ' '.join(nice_parts)
                icon_path = ressources_manager.get_icon_path(
                    '_'.join(name_parts[-2:])[:-1])
                pixmap = QtGui.QPixmap(icon_path)
                icon = QtGui.QIcon(pixmap)
                button = QtWidgets.QPushButton(icon, nice_name)
                button.clicked.connect(callback)
                group_layout.addWidget(button)
            group_layouts.append(group_layout)
            layout.addWidget(group_box)

        select_layout, create_layout = group_layouts

        select_controllers_combo_box = QtWidgets.QComboBox()
        self.select_modes = ['all', 'body', 'facial']
        select_controllers_combo_box.addItems(self.select_modes)
        select_controllers_combo_box.setMaximumWidth(50)
        select_controllers_combo_box.activated.connect(
            self.select_controllers_combo_box_activated)

        select_controllers_layout = QtWidgets.QHBoxLayout()
        select_controllers_button = QtWidgets.QPushButton('Select controllers')
        select_controllers_button.clicked.connect(self.select_controllers)

        select_controllers_layout.addWidget(select_controllers_combo_box)
        select_controllers_layout.addWidget(select_controllers_button)

        select_layout.addLayout(select_controllers_layout)

        # Set
        set_group_box = QtWidgets.QGroupBox('Set')
        set_layout = QtWidgets.QVBoxLayout()
        set_layout.addWidget(tangent_ui.TangentUi(self.model))
        set_group_box.setLayout(set_layout)

        # Time Offset
        time_offset_group_box = QtWidgets.QGroupBox('Time Offset')
        time_offset_layout = QtWidgets.QVBoxLayout()
        time_offset_layout.addWidget(time_offset_ui.TimeOffsetUi(self.model))
        time_offset_group_box.setLayout(time_offset_layout)

        layout.addWidget(set_group_box)
        layout.addWidget(time_offset_group_box)
        layout.addStretch()

        self.setLayout(layout)

    # Private methods #########################################################
    def select_all_anim_curves(self):
        animation.select_anim_curves()

    def select_controllers(self):
        selection.select_controllers(
            self.select_modes[self.model.used_selected_mode])

    def create_snapped_locators(self):
        create_items.create_snapped_locators()

    def create_snapped_controllers(self):
        rig_tools.create_snapped_controller()

    def select_controllers_combo_box_activated(self, index):
        logger = logging.getLogger('select_controllers_combo_box_activated')
        logger.setLevel(logging.DEBUG)
        self.model.used_selected_mode = index
        logger.debug(
            'self.model.used_selected_mode: {}'.format(
                self.model.used_selected_mode))
