from smks_core.logging import LOGGER
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs import holders, smart_widgets as sw
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog


# from supa.lib.py_tools.projects.BrawlStars import patches


class StickerfaceToolsDialog(MayaDockableDialog):
    ui_name = 'Squash_Dialog'

    def __init__(self, parent=None):
        # self.model = model
        super(StickerfaceToolsDialog, self).__init__(parent=parent)

        self.setLayout(QtWidgets.QVBoxLayout())
        list_wid = QtWidgets.QListWidget()
        self.layout().addWidget(list_wid)
        # self.icon = sw.SmartIcon('squash')
        # self.setWindowIcon(self.icon)

        # self.meshes_holder = holders.SmartHolder(
        #     label='Squashable Geometries',
        #     icon='mesh',
        #     item_type='mesh',
        #     multi=True,
        # )

        # self.edges_holder = holders.SmartHolder(
        #     label='Rivet Edges',
        #     icon='rivet',
        #     item_type='edge',
        #     multi=True,
        # )
        # self.layout().addWidget(self.meshes_holder)
        # self.layout().addWidget(self.edges_holder)
        # self.layout().addWidget(
        #     sw.SmartButton(self._add_squash, icon=self.icon))
        self.layout().addStretch(1)

    @property
    def selected_meshes(self):
        return self.meshes_holder.get()

    @property
    def selected_edges(self):
        return self.edges_holder.get()

    def _remove_from_stickerface(self):
        LOGGER.info('Removing {} from stickerface...'.format(
            self.selected_shape))

    def _add_to_stickerface(self):
        LOGGER.info('Adding {} to stickerface...'.format(self.selected_shape))
