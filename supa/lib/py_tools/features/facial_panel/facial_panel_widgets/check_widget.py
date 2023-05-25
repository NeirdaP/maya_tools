from qtpy import QtWidgets

from smks_core.logging import LOGGER
from smks_core.pipe import HIDE_SET_NAME, HEAD_CHILDREN_SET_NAME, \
    RESULTS_SET_NAME
from smks_core.rigging.selection_sets import create_set
from smks_core.test import test_facial_scene

from supa.lib.py_tools.qt import smart_widgets as sw, smart_dialogs
from supa.lib.py_tools.qt.decorators import notify_user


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

    @notify_user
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
        set_members = self.controller.selected_items
        result_set = create_set(
            set_members, set_name=RESULTS_SET_NAME,
            fill_existing=True,
            delete_old=self.model.replace_result_set)
        LOGGER.debug(f'Updated result_set: {result_set}')

    def _add_to_head_children_set(self):
        """
        Add To Head Children Set.

        This set must contain the root item to be parented to the
        head controller.
        """
        set_members = self.controller.selected_items
        head_children_set = create_set(
            set_members, set_name=HEAD_CHILDREN_SET_NAME, fill_existing=True,
            delete_old=self.model.replace_head_children_set)
        LOGGER.debug(f'Updated head_children_set: {head_children_set}')

    def _add_to_hide_set(self):
        """
        Add To Hide Set.

        This set must contain the root items whose the entire hierarchy should
        be hidden during animation process.
        """
        set_members = self.controller.selected_items
        head_children_set = create_set(
            set_members, set_name=HIDE_SET_NAME,
            fill_existing=True,
            delete_old=self.model.replace_head_children_set)
        LOGGER.debug(f'Updated head_children_set: {head_children_set}')

    def _add_to_results_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_result_set = True
        else:
            self.model.replace_result_set = False
        LOGGER.debug(f'self.model.replace_result_set: '
                     f'{self.model.replace_result_set}')

    def _add_to_head_children_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_head_children_set = True
        else:
            self.model.replace_head_children_set = False
        LOGGER.debug(f'self.model.replace_head_children_set: '
                     f'{self.model.replace_head_children_set}')

    def _add_to_hide_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_hide_set = True
        else:
            self.model.replace_hide_set = False
        LOGGER.debug(f'self.model.replace_hide_set: '
                     f'{self.model.replace_hide_set}')
