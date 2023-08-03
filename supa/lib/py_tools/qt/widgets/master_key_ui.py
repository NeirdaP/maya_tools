from smks_core.logging import LOGGER
from qtpy import QtWidgets
from supa.lib.py_tools.qt import decorators, combo_boxes
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.utils.maya import display, history, scene, selection


class DisplayTypeUi(QtWidgets.QGroupBox):
    def __init__(self, title='Display Type', *args, **kwargs):
        """Constructor."""
        super(DisplayTypeUi, self).__init__(title, *args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        self.display_type_combo_box = combo_boxes.DisplayTypeComboBox()

        options_layout = QtWidgets.QHBoxLayout()
        self.ignore_disabled_check_box = QtWidgets.QCheckBox('Ignore Disabled')
        self.ignore_connected_check_box = QtWidgets.QCheckBox(
            'Ignore Connected')
        self.force_locked_check_box = QtWidgets.QCheckBox('Force Locked')

        options_layout.addWidget(self.ignore_disabled_check_box)
        options_layout.addWidget(self.ignore_connected_check_box)
        options_layout.addWidget(self.force_locked_check_box)

        set_display_type_btn = sw.SmartButton(
            self._set_display_type, icon=sw.SmartIcon(
                'display', color='yellow'))

        self.layout().addWidget(self.display_type_combo_box)
        self.layout().addLayout(options_layout)
        self.layout().addWidget(set_display_type_btn)

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    @property
    def display_type(self):
        return self.display_type_combo_box.get()

    @property
    def ignore_disabled(self):
        return self.ignore_disabled_check_box.isChecked()

    @property
    def ignore_connected(self):
        return self.ignore_connected_check_box.isChecked()

    @property
    def force_locked(self):
        return self.force_locked_check_box.isChecked()

    @property
    def all_transforms(self):
        return scene.get_all_transforms()

    @decorators.notify_user
    def _set_display_type(self):
        if self.selected_transforms:
            items = self.selected_transforms
        else:
            items = self.all_transforms
        LOGGER.info('self.display_type: {}'.format(self.display_type))
        LOGGER.info('self.ignore_disabled: {}'.format(self.ignore_disabled))
        LOGGER.info('self.force_locked: {}'.format(self.force_locked))
        LOGGER.info('self.ignore_connected: {}'.format(self.ignore_connected))
        display.set_items_display_type(
            items, value=self.display_type,
            ignore_disabled=self.ignore_disabled,
            force=self.force_locked,
            ignore_connected=self.ignore_connected)


class LockNodeUi(QtWidgets.QWidget):
    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(LockNodeUi, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QHBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        for callback, icon_name, icon_color in (
                [self._lock_nodes, 'lock', 'red'],
                [self._unlock_nodes, 'unlock', 'light green']):
            self.layout().addWidget(sw.SmartButton(
                callback, icon=sw.SmartIcon(icon_name, color=icon_color)))

    @decorators.notify_user
    def _lock_nodes(self):
        from smks_core.utils.maya import scene, selection
        scene.lock_nodes(selection.get_selected_items(), True)

    @decorators.notify_user
    def _unlock_nodes(self):
        from smks_core.utils.maya import scene, selection
        scene.lock_nodes(selection.get_selected_items(), False)


class HistoryUi(QtWidgets.QWidget):
    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(HistoryUi, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QHBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.layout().addWidget(sw.SmartButton(
            self._reveal_history, icon=sw.SmartIcon('reveal_history')))

    @decorators.notify_user
    def _reveal_history(self):
        history.make_interesting()


class MaterKeyUi(MayaDockableDialog):
    """Create MAster Key tool box."""

    ui_name = 'Master Key'

    def __init__(self, parent=None):
        """Constructor."""
        super(MaterKeyUi, self).__init__(parent=parent)

        # Qt
        self.setWindowIcon(sw.SmartIcon('key', color='yellow'))
        self.setLayout(QtWidgets.QVBoxLayout())
        for widget in (DisplayTypeUi, LockNodeUi, HistoryUi):
            self.layout().addWidget(widget())
