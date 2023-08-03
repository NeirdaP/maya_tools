from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from smks_core.utils.maya import sets
from smks_core.rigging.automonk import character_sets
from supa.lib.py_tools.qt import smart_widgets as sw


class ObjectSetsDialogModel():
    def __init__(self):
        self.selected_object_type = []
        self.found_items = []
        self.full_scene = False


class ObjectSetsDialog(MayaDockableDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Object_Sets_Dialog'

    def __init__(self, parent=None):
        super(ObjectSetsDialog, self).__init__(parent=parent)
        self.setLayout(QtWidgets.QVBoxLayout())

        self.select_non_set_members_cb = QtWidgets.QCheckBox(
            'Select non-set Members')
        self.layout().addWidget(self.select_non_set_members_cb)
        for callback, icon_name in (
                (self._create_skin_character_sets, None),
                (self._create_anim_character_sets, None),
                (self._additionnal_set, None),
                (self._facial_additionnal_set, None),
                (self._get_non_set_members_by_pattern, 'none'),
        ):
            if icon_name is None:
                icon_name = 'objectSet'
            self.layout().addWidget(sw.SmartButton(
                callback, icon=sw.SmartIcon(icon_name)))

    @property
    def select_non_set_members(self):
        return self.select_non_set_members_cb.isChecked()

    @property
    def patterns(self):
        return ('*anim', 'facial:*anim')

    def _create_skin_character_sets(self):
        """Create all_anim_set and all its children"""
        character_sets.create_character_sets('skin')

    def _create_anim_character_sets(self):
        """Create all_anim_set and all its children"""
        character_sets.create_character_sets('anim')

    def _additionnal_set(self):
        """Create additionnal_anim_set"""
        character_sets.additionnal_set()

    def _facial_additionnal_set(self):
        """Create facial:additionnal_anim_set"""
        character_sets.facial_additionnal_set()

    def _get_non_set_members_by_pattern(self):
        """Get a list of non set members base on given name pattern"""
        sets.get_non_set_members_by_pattern(
            patterns=self.patterns,
            select=self.select_non_set_members)
