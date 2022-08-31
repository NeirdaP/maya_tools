from smks_core.logging import LOGGER, SPACE
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.widgets import facial_create_ui
from smks_core.utils.maya import selection
from smks_core.test import test_facial_scene
from smks_core.rigging import selection_sets
from smks_core.pipe import RESULTS_SET_NAME, HEAD_CHILDREN_SET_NAME
from smks_core.pipe import HIDE_SET_NAME
from smks_core.rigging.facial import bcs_tools


class FacialDialogModel():
    """Facial Ui Model Class."""

    def __init__(self):
        """Constructor."""
        LOGGER.debug('FacialDialogModel')
        self.replace_result_set = False
        self.replace_head_children_set = False
        self.replace_hide_set = False


class FacialDialog(MayaDockableDialog):
    """Facial Ui Model."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'facial_dialog'

    def __init__(self, model_instance, *args, **kwargs):
        """Constructor."""

        super(FacialDialog, self).__init__(*args, **kwargs)

        self.model = model_instance
        self.current_tab = None

        self.setLayout(QtWidgets.QVBoxLayout())

        tabs = QtWidgets.QTabWidget()
        tabs.currentChanged.connect(self.current_tab_changed)
        self.layout().addWidget(tabs)

        # Create Widget ----------------------------------------------------
        tabs.addTab(facial_create_ui.FacialCreateUi(), 'Create')
        tabs.addTab(CheckWidget(), 'Check')
        tabs.addTab(CleanTab(), 'Clean')

    # tab_changed callbacks
    def current_tab_changed(self, info):
        LOGGER.debug('current_tab_changed to {}'.format(info))
        self.current_tab = info
        LOGGER.debug('self.current_tab is now: {}...'.format(
            self.current_tab))


class CheckWidget(QtWidgets.QWidget):
    """Check Tab Widget"""

    def __init__(self, parent=None):
        super(CheckWidget, self).__init__(parent=parent)
        self.setLayout(QtWidgets.QVBoxLayout())

        # Create Result Set Button --------------------------------------------
        set_buttons_layout = QtWidgets.QGridLayout()
        settings = (
            (
                'Add Selection to results_set',
                self._add_to_results_set_check_box_changed,
                self._add_to_results_set,
                'objectSet',
            ),
            (
                'Add Selection to head_children_set',
                self._add_to_head_children_set_check_box_changed,
                self._add_to_head_children_set,
                'parent',
            ),
            (
                'Add Selection to hide_set',
                self._add_to_hide_set_check_box_changed,
                self._add_to_hide_set,
                'visible',
            ),
        )
        i = 0
        for label, cb_callback, bt_callback, icon_name in settings:
            replace_label = QtWidgets.QLabel('Replace old')
            check_box = QtWidgets.QCheckBox()
            check_box.stateChanged.connect(cb_callback)
            button = sw.SmartButton(
                callback=bt_callback, icon=sw.SmartIcon(icon_name))
            stretch_layout = QtWidgets.QHBoxLayout()

            stretch_layout.addWidget(replace_label)
            stretch_layout.addStretch()

            set_buttons_layout.addWidget(button, i, 0)
            set_buttons_layout.addWidget(check_box, i, 1)
            set_buttons_layout.addLayout(stretch_layout, i, 2)
            i += 1
        self.layout().addLayout(set_buttons_layout)
        self.layout().addWidget(sw.SmartButton(self._check_scene, ))
        self.layout().addStretch()

    @decorators.notify_user
    def _check_scene(self):
        success_message = test_facial_scene.run()
        dialog = smart_dialogs.InfoDialog(success_message)
        dialog.exec_()

    def _add_to_results_set(self):
        """
        Add To Result Set.

        Add selected items to the result set which should contain any
        final geometry that should affect the main model as blendshapes
        (head, eyebrows, eyelids, etc...)
        Their name should follow that pattern:
        - head_result_bs -> head_msh or body_msh
        - eyebrows_result_bs -> eyebrows_msh
        - lidHigh_result_bs -> lidHigh_msh
        """
        set_members = selection.get_selected_items()
        result_set = selection_sets.create_set(
            set_members, set_name=RESULTS_SET_NAME,
            fill_existing=True,
            delete_old=self.model.replace_result_set)
        LOGGER.debug('Updated result_set: {}'.format(result_set))

    def _add_to_head_children_set(self):
        """
        Add To Head Children Set.

        This set must contain the root item to be parented to the
        head controller.
        """
        set_members = selection.get_selected_items()
        head_children_set = selection_sets.create_set(
            set_members, set_name=HEAD_CHILDREN_SET_NAME,
            fill_existing=True,
            delete_old=self.model.replace_head_children_set)
        LOGGER.debug('Updated head_children_set: {}'.format(
            head_children_set))

    def _add_to_hide_set(self):
        """
        Add To Hide Set.

        This set must contain the root items whose the entire hierarchy should
        be hidden during animation process.
        """
        set_members = selection.get_selected_items()
        head_children_set = selection_sets.create_set(
            set_members, set_name=HIDE_SET_NAME,
            fill_existing=True,
            delete_old=self.model.replace_head_children_set)
        LOGGER.debug('Updated head_children_set: {}'.format(
            head_children_set))

    def _add_to_results_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_result_set = True
        else:
            self.model.replace_result_set = False
        LOGGER.debug(
            'self.model.replace_result_set: {}'
            .format(self.model.replace_result_set))

    def _add_to_head_children_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_head_children_set = True
        else:
            self.model.replace_head_children_set = False
        LOGGER.debug(
            'self.model.replace_head_children_set: {}'
            .format(self.model.replace_head_children_set))

    def _add_to_hide_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_hide_set = True
        else:
            self.model.replace_hide_set = False
        LOGGER.debug('self.model.replace_hide_set: {}'.format(
            self.model.replace_hide_set))


class CleanTab(QtWidgets.QWidget):
    """Check Tab Widget"""

    def __init__(self, parent=None):
        super(CleanTab, self).__init__(parent=parent)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().addWidget(sw.SmartButton(callback=self._clean_bcs_nodes))
        self.layout().addStretch()

    def _get_bcs_nodes(self):
        """
        Return all bcs nodes in the scene
        """
        bcs_nodes = bcs_tools.get_bcs_nodes()
        LOGGER.info('Found {} bcs_nodes in the scene'.format(bcs_nodes))
        for bcs_node in bcs_nodes:
            LOGGER.info('{}- {}'.format(SPACE, bcs_node))
        return bcs_nodes

    def _clean_bcs_nodes(self):
        """
        Remove every bcs node from the scene
        """
        bcs_nodes = self._get_bcs_nodes()
        if bcs_nodes:
            confirm_dialog = smart_dialogs.ConfirmDialog(
                'You are about to delete {} DPK_bcs nodes from the scene. Do '
                'you wish to continue?'.format(format(len(bcs_nodes))))
            if confirm_dialog.exec_():
                bcs_tools.clean_bcs_nodes(bcs_nodes)
            else:
                raise RuntimeError('Aborted by User.')
        else:
            smart_dialogs.InfoDialog('No DPK_bcs node in the scene :)')
