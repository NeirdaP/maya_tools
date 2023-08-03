from smks_core.logging import LOGGER
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import holders
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.projects.BrawlStars import patches


class SquashDialog(MayaDockableDialog):
    ui_name = 'Squash_Dialog'

    def __init__(self, parent=None):
        # self.model = model
        super(SquashDialog, self).__init__(parent=parent)

        self.setLayout(QtWidgets.QVBoxLayout())
        self.icon = sw.SmartIcon('squash')
        self.setWindowIcon(self.icon)

        self.meshes_holder = holders.SmartHolder(
            label='Squashable Geometries',
            icon='mesh',
            item_type='mesh',
            multi=True,
        )

        self.edges_holder = holders.SmartHolder(
            label='Rivet Edges',
            icon='rivet',
            item_type='edge',
            multi=True,
        )

        self.apply_patch_check_box = QtWidgets.QCheckBox('Apply Scale Patch')
        self.apply_patch_check_box.setChecked(True)

        self.layout().addWidget(
            sw.SmartButton(self._run_patch_only, icon=sw.SmartIcon('patch')))
        self.layout().addWidget(self.meshes_holder)
        self.layout().addWidget(self.edges_holder)
        self.layout().addWidget(self.apply_patch_check_box)
        self.layout().addWidget(
            sw.SmartButton(self._add_squash, icon=self.icon))
        self.layout().addStretch(1)

    @property
    def selected_meshes(self):
        return self.meshes_holder.get()

    @property
    def selected_edges(self):
        return self.edges_holder.get()

    def _add_squash(self):
        LOGGER.info('Selected meshes: {}'.format(self.selected_meshes))
        LOGGER.info('Selected edges: {}'.format(self.selected_edges))
        patches.squash_patch(
            self.selected_meshes, edges=self.selected_edges,
            apply_patch=self.apply_patch_check_box.isChecked())

    def _run_patch_only(self):
        patches.squash_scale_patch()
