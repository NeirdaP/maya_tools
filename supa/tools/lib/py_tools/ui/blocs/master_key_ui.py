import logging
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import decorators, dockable_ui
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from smks_core.utils.maya import display, scene, selection


class MaterKeyUi(dockable_ui.DockableUi):
    """Create MAster Key tool box."""

    ui_name = 'Hps Facial Autorig'

    def __init__(self, parent=None):
        """Constructor."""
        super(MaterKeyUi, self).__init__(parent=parent)

        self.display_type = 0

        # Qt
        self.setWindowIcon(sw.SmartIcon('key', color='yellow'))
        layout = QtWidgets.QVBoxLayout()

        # lock_nodes_btn = sw.SmartButton(
        #     self.lock_nodes, icon=sw.SmartIcon('lock', color='light green'))

        options_layout = QtWidgets.QHBoxLayout()
        self.ignore_disabled_check_box = QtWidgets.QCheckBox('Ignore Disabled')
        self.ignore_connected_check_box = QtWidgets.QCheckBox(
            'Ignore Connected')
        self.force_locked_check_box = QtWidgets.QCheckBox('Force Locked')

        options_layout.addWidget(self.ignore_disabled_check_box)
        options_layout.addWidget(self.ignore_connected_check_box)
        options_layout.addWidget(self.force_locked_check_box)

        set_display_type_btn = sw.SmartButton(
            self.set_display_type,
            icon=sw.SmartIcon('display', color='yellow'))

        lock_nodes_btn = sw.SmartButton(
            self.lock_nodes, icon=sw.SmartIcon('lock', color='red'))

        unlock_nodes_btn = sw.SmartButton(
            self.unlock_nodes,
            icon=sw.SmartIcon('unlock', color='light green'))

        layout.addLayout(options_layout)
        layout.addWidget(set_display_type_btn)
        layout.addWidget(lock_nodes_btn)
        layout.addWidget(unlock_nodes_btn)

        self.setLayout(layout)

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    @property
    def all_transforms(self):
        return scene.get_all_transforms()

    @property
    def ignore_disabled(self):
        return self.ignore_disabled_check_box.isChecked()

    @property
    def ignore_connected(self):
        return self.ignore_connected_check_box.isChecked()

    @property
    def force_locked(self):
        return self.force_locked_check_box.isChecked()

    @decorators.notify_user
    def lock_nodes(self):
        from smks_core.utils.maya import scene, selection
        scene.lock_nodes(selection.get_selected_items(), True)

    @decorators.notify_user
    def unlock_nodes(self):
        from smks_core.utils.maya import scene, selection
        scene.lock_nodes(selection.get_selected_items(), False)

    @decorators.notify_user
    def set_display_type(self):
        if self.selected_transforms:
            items = self.selected_transforms
        else:
            items = self.all_transforms
        logging.info('self.display_type: {}'.format(self.display_type))
        logging.info('self.ignore_disabled: {}'.format(self.ignore_disabled))
        logging.info('self.force_locked: {}'.format(self.force_locked))
        logging.info('self.ignore_connected: {}'.format(self.ignore_connected))
        display.set_items_display_type(
            items, value=self.display_type,
            ignore_disabled=self.ignore_disabled,
            force=self.force_locked,
            ignore_connected=self.ignore_connected)
