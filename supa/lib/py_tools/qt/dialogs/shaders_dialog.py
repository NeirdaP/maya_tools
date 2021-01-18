import logging
from qtpy import QtWidgets
from supa.lib.py_tools.qt import smart_dialogs, holders, smart_widgets as sw
# from supa.lib.py_tools.projects.BrawlStars import patches


class ShadersDialog(smart_dialogs.DockableDialog):
    ui_name = 'Shaders_Dialog'

    def __init__(self, parent=None):
        # self.model = model
        super(ShadersDialog, self).__init__(parent=parent)

        self.setLayout(QtWidgets.QVBoxLayout())

        self.shaded_geometry_holder = holders.SmartHolder(
            label='Shaded Geometry',
            icon='mesh',
            item_type='mesh',
            multi=False,
            callback=self._list_shapes,
        )
        self.layout().addWidget(self.shaded_geometry_holder)

        self.shapes_list_wid = QtWidgets.QListWidget()
        self.layout().addWidget(self.shapes_list_wid)

        self.layout().addStretch(1)

    @property
    def selected_shaded_geometry(self):
        return self.shaded_geometry_holder.get()

    @property
    def selection_shapes(self):
        return self.selected_shaded_geometry.getShapes()

    @property
    def selection_shaders(self):
        return self._selection_shaders

    def _list_shapes(self):
        logging.info("Listing {}'s shapes...".format(
            self.selected_shaded_geometry))
        self.shapes_list_wid.clear()
        self.shapes_list_wid.addItems(self.selection_shapes)
