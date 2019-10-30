import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import extendable_model, dockable_ui
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.ui.blocs import tangent_ui, time_offset_ui
from supa.tools.lib.py_tools.ui.blocs import mass_constrain_ui
from supa.tools.lib.py_tools.maya import animation, create_items, selection
from supa.tools.lib.py_tools.rigging import rig_tools

# reload(extendable_model)
# reload(dockable_ui)
# reload(ressources_manager)
# reload(animation)
# reload(create_items)
# reload(selection)
# reload(rig_tools)
# reload(tangent_ui)
# reload(time_offset_ui)
# reload(mass_constrain_ui)


class AnimationUiModel(extendable_model.ExtendableModel):
    """Animation UI Model."""

    def __init__(self):
        """Constructor."""
        super(AnimationUiModel, self).__init__()

        self.used_selected_mode = 0
        self.allow_inter_frames = False
        self.old_frame = 1
        self.new_frame = 1


class AnimationUi(dockable_ui.DockableUi):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'animation_ui'

    def __init__(self, model, parent=None):
        """Constructor."""
        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        self.model = model

        super(AnimationUi, self).__init__(parent=parent)

        # Model extend
        extra_models = (
            time_offset_ui.TimeOffsetUiModel(),
            mass_constrain_ui.MassConstrainUiModel()
        )
        for extra_model in extra_models:
            self.model.extend_model(extra_model)

        # Qt
        main_layout = QtWidgets.QVBoxLayout()

        labels = ('Select', 'Create')
        settings = {
            'Select': (
                animation.select_anim_curves,
            ),
            'Create': (
                create_items.create_snapped_locators,
                rig_tools.create_snapped_controller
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
            main_layout.addWidget(group_box)

        select_layout, create_layout = group_layouts

        select_controllers_combo_box = QtWidgets.QComboBox()
        self.select_modes = ['all', 'body', 'facial']
        select_controllers_combo_box.addItems(self.select_modes)
        select_controllers_combo_box.setMaximumWidth(50)
        select_controllers_combo_box.activated.connect(
            self._update_select_mode)

        select_controllers_layout = QtWidgets.QHBoxLayout()
        select_controllers_button = QtWidgets.QPushButton('Select controllers')
        select_controllers_button.clicked.connect(self._select_controllers)

        select_controllers_layout.addWidget(select_controllers_combo_box)
        select_controllers_layout.addWidget(select_controllers_button)

        select_layout.addLayout(select_controllers_layout)

        settings = (
            ('Set', tangent_ui.TangentUi),
            ('Constrain', mass_constrain_ui.MassConstrainUi),
            ('Time Offset', time_offset_ui.TimeOffsetUi),
        )
        for label, widget in settings:
            group_box = QtWidgets.QGroupBox(label)
            layout = QtWidgets.QVBoxLayout()
            layout.addWidget(widget(self.model))
            group_box.setLayout(layout)
            main_layout.addWidget(group_box)

        main_layout.addStretch()

        self.setLayout(main_layout)

    # Private methods #########################################################
    def _select_controllers(self):
        selection.select_controllers(
            self.select_modes[self.model.used_selected_mode])

    def _update_select_mode(self, index):
        logger = logging.getLogger('_update_select_mode')
        logger.setLevel(logging.DEBUG)
        self.model.used_selected_mode = index
        logger.debug('self.model.used_selected_mode: {}'.format(
            self.model.used_selected_mode))
