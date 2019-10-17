import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt import dockable_ui, dialogs
from supa.tools.lib.py_tools.ui.blocs import facial_create_ui
from supa.tools.lib.py_tools.maya import create_items, selection
from supa.tools.lib.py_tools.rigging import facial_tools
from supa.tools.lib.py_tools.pipe import lib
from supa.tools.lib.py_tools.qt import smart_widgets as sw

# reload(dialogs)
# reload(dockable_ui)
# reload(facial_create_ui)
# reload(create_items)
# reload(selection)
# reload(facial_tools)
# reload(ressources_manager)
# reload(lib)
# reload(sw)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.DEBUG)

check_icon_path = ressources_manager.get_icon_path('zoom.png')
results_set_icon_path = ressources_manager.get_icon_path('objectSet')
head_children_icon_path = ressources_manager.get_icon_path('parent.png')
hide_icon_path = ressources_manager.get_icon_path('visible.png')


class FacialUiModel():
    def __init__(self):
        LOGGER.debug('FacialUiModel')
        self.replace_result_set = False
        self.replace_head_children_set = False
        self.replace_hide_set = False


class FacialUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'facial_ui'

    def __init__(self, model_instance, parent=None):
        logger = logging.getLogger('__init__')
        logger.setLevel(logging.DEBUG)

        self.model = model_instance
        self.current_tab = None

        # Delete any previous instances that is detected.
        # (Do this before parenting self to main window!)
        self.delete_instances()

        super(FacialUi, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()
        self.setLayout(layout)

        tabs = QtWidgets.QTabWidget()
        tabs.currentChanged.connect(self.current_tab_changed)
        layout.addWidget(tabs)

        # Create Widget ----------------------------------------------------
        tabs.addTab(facial_create_ui.FacialCreateUi(), 'Create')
        # ---------------------------------------------------------------------

        # Check Tab Widget
        check_tab = QtWidgets.QWidget()
        check_layout = QtWidgets.QVBoxLayout()
        tabs.addTab(check_tab, 'Check')

        # Create Result Set Button --------------------------------------------
        set_buttons_layout = QtWidgets.QGridLayout()
        settings = (
            (
                'Add Selection to results_set',
                self._add_to_results_set_check_box_changed,
                'This set must contain geomtries that will become blenshapes',
                self._add_to_results_set_button_pushed,
                results_set_icon_path,
            ),
            (
                'Add Selection to head_children_set',
                self._add_to_head_children_set_check_box_changed,
                'This set must contain the root item to be parented to head '
                'controller',
                self._add_to_head_children_set_button_pushed,
                head_children_icon_path,
            ),
            (
                'Add Selection to hide_set',
                self._add_to_hide_set_check_box_changed,
                'This set must contain the root items whose the entire '
                'hierarchy shall be hidden',
                self._add_to_hide_set_button_pushed,
                hide_icon_path,
            ),
        )
        i = 0
        for label, cb_callback, tooltip, bt_callback, icon_path in settings:
            replace_label = QtWidgets.QLabel('Replace old')
            check_box = QtWidgets.QCheckBox()
            check_box.stateChanged.connect(cb_callback)
            button = QtWidgets.QPushButton(label)
            button.setToolTip(tooltip)
            button.clicked.connect(bt_callback)
            pixmap = QtGui.QPixmap(icon_path)
            icon = QtGui.QIcon(pixmap)
            button.setIcon(icon)
            stretch_layout = QtWidgets.QHBoxLayout()

            stretch_layout.addWidget(replace_label)
            stretch_layout.addStretch()

            set_buttons_layout.addWidget(button, i, 0)
            set_buttons_layout.addWidget(check_box, i, 1)
            set_buttons_layout.addLayout(stretch_layout, i, 2)
            i += 1
        # ---------------------------------------------------------------------
        check_layout.addLayout(set_buttons_layout)

        # Check Button --------------------------------------------------------
        # check_scene_button = QtWidgets.QPushButton('Check Facial Scene')
        # check_scene_button.clicked.connect(self._check_scene_button_pushed)
        # check_pixmap = QtGui.QPixmap(check_icon_path)
        # check_icon = QtGui.QIcon(check_pixmap)
        # check_scene_button.setIcon(check_icon)

        check_scene_button = sw.SmartButton(self._check_scene_button_pushed, )

        check_layout.addWidget(check_scene_button)
        check_layout.addStretch()
        check_tab.setLayout(check_layout)
        # ---------------------------------------------------------------------

    @staticmethod
    def _check_scene_button_pushed():
        result = facial_tools.check_facial_scene()
        LOGGER.debug('result: {}'.format(result))
        success, message = result
        LOGGER.debug('success: {}'.format(success))
        LOGGER.debug('message: {}'.format(message))
        new_message = ['- ' + m for m in message]
        message_str = '\n'.join(new_message)
        dialog = None
        if success > 0:
            dialog = dialogs.Dialog(message_str)
        else:
            amount = len(message)
            plural = ''
            if amount > 1:
                plural = 's'
            dialog = dialogs.WarningDialog(
                '{} error{} were found:\n{}'
                .format(amount, plural, message_str))
        dialog.exec_()

    def _add_to_results_set_button_pushed(self):
        set_members = selection.get_selected_items()
        result_set = create_items.create_set(
            set_members, set_name=lib.RESULTS_SET_NAME,
            fill_existing=True,
            delete_old=self.model.replace_result_set)
        LOGGER.info('Updated result_set: {}'.format(result_set))

    def _add_to_head_children_set_button_pushed(self):
        set_members = selection.get_selected_items()
        head_children_set = create_items.create_set(
            set_members, set_name=lib.HEAD_CHILDREN_SET_NAME,
            fill_existing=True,
            delete_old=self.model.replace_head_children_set)
        LOGGER.info('Updated head_children_set: {}'.format(head_children_set))

    def _add_to_hide_set_button_pushed(self):
        set_members = selection.get_selected_items()
        head_children_set = create_items.create_set(
            set_members, set_name=lib.HIDE_SET_NAME,
            fill_existing=True,
            delete_old=self.model.replace_head_children_set)
        LOGGER.info('Updated head_children_set: {}'.format(head_children_set))

    # tab_changed callbacks
    def current_tab_changed(self, info):
        LOGGER.debug('current_tab_changed to {}'.format(info))
        self.current_tab = info
        LOGGER.debug('self.current_tab is now: {}...'.format(self.current_tab))

    def _add_to_results_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_result_set = True
        else:
            self.model.replace_result_set = False
        LOGGER.info(
            'self.model.replace_result_set: {}'
            .format(self.model.replace_result_set))

    def _add_to_head_children_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_head_children_set = True
        else:
            self.model.replace_head_children_set = False
        LOGGER.info(
            'self.model.replace_head_children_set: {}'
            .format(self.model.replace_head_children_set))

    def _add_to_hide_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_hide_set = True
        else:
            self.model.replace_hide_set = False
        LOGGER.info(
            'self.model.replace_hide_set: {}'
            .format(self.model.replace_hide_set))
